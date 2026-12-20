"""IID declaration lifecycle use case and explicit integration boundaries.

The supplied DDL declares no foreign keys; 15 were added to the dev database from
the legacy JPA mappings (see requirements.md, Relationships), and the derivations
are declarative rules in iid_declaration_rules.py. These functions keep the
procedural lifecycle (validation gates, clone, integrations) that is not a rule.

Feature: IID-01
Feature: IID-02
Feature: IID-03
Feature: IID-04
Feature: IID-05
Feature: IID-06
Feature: IID-07
Feature: IID-08
Feature: IID-09
Feature: IID-10
Feature: IID-11
Feature: IID-12
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import re
import unicodedata
from typing import Any, Callable, Iterable, Mapping, NamedTuple, Protocol, Sequence

from database import models


class Eligibility(NamedTuple):
    allowed: bool
    reasons: tuple[str, ...]


class ValidationIssue(NamedTuple):
    requirement: str
    field: str
    message: str
    critical: bool = True


class ShipmentResolution(NamedTuple):
    shipment_oid: Any | None
    tracking_number: str
    transaction_number: Any | None
    persist_transaction_number: bool


class CloneTargetResult(NamedTuple):
    shipment_oid: Any
    transaction_number: int | None
    cloned: bool
    reasons: tuple[str, ...] = ()


class Brokerage(Protocol):
    def generate_transaction_number(
        self, shipment: Mapping[str, Any], user_id: str
    ) -> int: ...


class ShipmentLocker(Protocol):
    def lock_shipment(self, shipment_oid: Any, transaction_number: int, user_id: str) -> None: ...


class MessagePublisher(Protocol):
    def publish(self, message: str) -> Any: ...


class MessageHolder(Protocol):
    def hold(self, message: str | bytes, shipment_oid: Any) -> Any: ...


class AimMessageBuilder(Protocol):
    def build(self, declaration: Mapping[str, Any]) -> str: ...


class AgencyGateway(Protocol):
    def transmit(self, payload: Mapping[str, Any]) -> Any: ...


class ClearanceGateway(Protocol):
    def notify(self, payload: Mapping[str, Any]) -> Any: ...


class UnconfiguredIntegration(RuntimeError):
    """Raised when an external system has no configured production adapter."""


class TransmissionBlocked(RuntimeError):
    def __init__(self, issues: Sequence[ValidationIssue]):
        self.issues = tuple(issues)
        super().__init__("IID transmission blocked by critical validation errors")


PRESERVE_IF_EMPTY_FIELDS = (
    "TRANSACTION_NBR",
    "PACKAGING_TYPE_CD",
    "DOCUMENT_SOURCE_CD",
    "ENTRY_LOC_CD",
    "EXAMINATION_LOC_NM",
    "EXPORT_STATE_CD",
    "EXPORT_COUNTRY_CD",
    "TOTAL_VALUE_DUTY_AMT",
    "REMARKS_FLG",
    "INSPT_ARRANGE_CMPLT_FLG",
    "EXTND_RELEASE_FLG",
    "DRIVER_WAITING_FLG",
    "WOOD_PACKING_FLG",
    "AWAITING_PERMIT_APP_FLG",
    "AMENDMENT_REASON_CD",
    "HC_LYMP_CELLS_ORGANS_FLG",
    "HC_MEDICAL_DEVICE_FLG",
    "HC_PMRA_SCHEDULED_FLG",
    "HC_PMRA_EXEMPT_FLG",
)

NOTICE_STATUS_MAP = {
    "0001": "matched",
    "0002": "not_matched",
    "0005": "release_pending",
    "0010": "carrier_reported",
    "0011": "carrier_arrived",
    "0013": "released",
    "0014": "rmd_pars_held",
    "0015": "rmd_pars_rejected",
    "0016": "authorized_to_deliver",
    "0018": "rmd_pars_transmit_accepted",
    "0020": "held",
    "0021": "rmd_pars_in_progress",
}

ACK_FUNCTION_MAP = {
    "961": "functional_acknowledgement",
    "312": "positive_application_acknowledgement",
    "313": "negative_application_acknowledgement",
    "23": "status_notice",
    "11": "csa_application_acknowledgement",
    "": "gis4_release",
}

RELEASE_NOTICE_TYPES = frozenset({"0013"})
SUBMITTED_STATUS_CODE = "007"
TIMEOUT_STATUS_CODE = "010"
DEFAULT_TIMEOUT_MINUTES = 30

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _value(row: Mapping[str, Any] | Any | None, key: str, default: Any = None) -> Any:
    if row is None:
        return default
    if isinstance(row, Mapping):
        return row.get(key, default)
    return getattr(row, key, default)


def _is_empty(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def evaluate_creation_eligibility(
    shipment: Mapping[str, Any],
    process_controls: Iterable[Mapping[str, Any]],
    pga_codes: Iterable[str],
) -> Eligibility:
    """Apply the clone service's verified, B3, OGA/PGA, HVS, and CI gates."""
    reasons: list[str] = []
    transaction = shipment.get("TRANSACTION_NBR")
    if transaction not in (None, "", 0, "0"):
        reasons.append("shipment already has a transaction number")

    controls = list(process_controls)
    verified = any(
        str(c.get("PROCESS_CONTROL_TYPE_DESC", "")).upper() == "VERIFD"
        and str(c.get("PROCESS_CONTROL_DATA_DESC", "")).lower() == "true"
        for c in controls
    )
    if not verified:
        reasons.append("shipment is not verified")

    estate_started = any(
        str(c.get("PROCESS_CONTROL_TYPE_DESC", "")).upper() == "ESTATE"
        and str(c.get("PROCESS_CONTROL_DATA_DESC", "")).upper() != "NES"
        for c in controls
    )
    if estate_started:
        reasons.append("B3/estate processing has started")

    oga_flag = str(shipment.get("OGA_SHIPMENT_FLG", "")).upper()
    has_pga = any(not _is_empty(code) for code in pga_codes)
    if not ((oga_flag == "Y") or (oga_flag == "N" and not has_pga)):
        reasons.append("OGA/PGA eligibility check failed")

    if not any(
        str(c.get("PROCESS_CONTROL_DATA_DESC", "")).upper() == "HVS"
        for c in controls
    ):
        reasons.append("shipment is not HVS")
    if not any(
        str(c.get("PROCESS_CONTROL_TYPE_DESC", "")).upper() == "CIENTR"
        and str(c.get("PROCESS_CONTROL_DATA_DESC", "")).lower() == "complete"
        for c in controls
    ):
        reasons.append("CI entry is not complete")

    return Eligibility(not reasons, tuple(reasons))


def assign_transaction_number(
    shipment: dict[str, Any],
    eligibility: Eligibility,
    user_id: str,
    brokerage: Brokerage,
    persist: Callable[[dict[str, Any]], None],
    lock: ShipmentLocker,
    record_activity: Callable[[Any, int, str, str], None],
) -> int:
    """Generate, persist, lock, and audit an eligible shipment via injected ports."""
    if not eligibility.allowed:
        raise ValueError("IID creation is not eligible: " + "; ".join(eligibility.reasons))
    shipment_oid = shipment["LOCAL_SHIPMENT_OID_NBR"]
    transaction_number = brokerage.generate_transaction_number(shipment, user_id)
    if not isinstance(transaction_number, int) or transaction_number <= 0:
        raise RuntimeError("Brokerage returned an invalid IID transaction number")
    shipment["TRANSACTION_NBR"] = transaction_number
    persist(shipment)
    lock.lock_shipment(shipment_oid, transaction_number, user_id)
    record_activity(shipment_oid, transaction_number, user_id, "IID transaction assigned")
    return transaction_number


def clone_declaration_data(
    source: Mapping[str, Sequence[Mapping[str, Any]]],
    transaction_number: int,
    user_id: str,
    target_ship_date: Any,
    now: str | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Copy the observed IID declaration tables to a new transaction number."""
    timestamp = now or datetime.now(timezone.utc).isoformat(timespec="seconds")
    table_names = (
        "IID_SHIPMENT",
        "IID_INVOICE",
        "IID_COMMODITY",
        "IID_COMMODITY_MANUFACTURE",
        "IID_LPCO_DETAILS",
        "IID_PGA_INDICATOR",
        "IID_COMMENT",
    )
    result: dict[str, list[dict[str, Any]]] = {}
    for table_name in table_names:
        copied: list[dict[str, Any]] = []
        for original in source.get(table_name, ()):
            row = dict(original)
            row["TRANSACTION_NBR"] = transaction_number
            if "LAST_MODIFIED_NM" in row:
                row["LAST_MODIFIED_NM"] = user_id
            if "LAST_MODIFIED_TMSTP" in row:
                row["LAST_MODIFIED_TMSTP"] = timestamp
            if "ETL_TMSTP" in row:
                row["ETL_TMSTP"] = timestamp
            if table_name == "IID_COMMENT" and "COMMENT_DT" in row:
                row["COMMENT_DT"] = timestamp
            if table_name == "IID_INVOICE" and target_ship_date is not None:
                row["INVOICE_DT"] = target_ship_date
            copied.append(row)
        result[table_name] = copied

    invoices = result["IID_INVOICE"]
    if invoices and result["IID_SHIPMENT"]:
        total = sum(
            (Decimal(str(row.get("TOTAL_INVOICE_CAD_AMT") or 0)) for row in invoices),
            Decimal(0),
        )
        result["IID_SHIPMENT"][0]["TOTAL_VALUE_DUTY_AMT"] = total
    return result


def clone_for_eligible_targets(
    source: Mapping[str, Sequence[Mapping[str, Any]]],
    targets: Sequence[Mapping[str, Any]],
    process_controls_by_oid: Mapping[Any, Iterable[Mapping[str, Any]]],
    pga_codes_by_oid: Mapping[Any, Iterable[str]],
    user_id: str,
    brokerage: Brokerage,
    persist_clone: Callable[[Mapping[str, Any], Mapping[str, Sequence[Mapping[str, Any]]]], None],
    lock: ShipmentLocker,
    record_clone_activity: Callable[[Any, int, Any, str], None],
    *,
    now: str | None = None,
) -> list[CloneTargetResult]:
    """Clone a source IID per eligible target, retaining invalid targets in results."""
    source_header = next(iter(source.get("IID_SHIPMENT", ())), {})
    source_transaction = source_header.get("TRANSACTION_NBR")
    if source_transaction in (None, "", 0, "0"):
        raise ValueError("source declaration has no transaction number")

    results: list[CloneTargetResult] = []
    for target in targets:
        shipment_oid = target.get("LOCAL_SHIPMENT_OID_NBR")
        eligibility = evaluate_creation_eligibility(
            target,
            process_controls_by_oid.get(shipment_oid, ()),
            pga_codes_by_oid.get(shipment_oid, ()),
        )
        if not eligibility.allowed:
            results.append(
                CloneTargetResult(shipment_oid, None, False, eligibility.reasons)
            )
            continue

        transaction_number = brokerage.generate_transaction_number(target, user_id)
        if not isinstance(transaction_number, int) or transaction_number <= 0:
            raise RuntimeError("Brokerage returned an invalid IID transaction number")
        cloned = clone_declaration_data(
            source,
            transaction_number,
            user_id,
            target.get("SHIP_DT"),
            now,
        )
        target_with_transaction = dict(target)
        target_with_transaction["TRANSACTION_NBR"] = transaction_number
        persist_clone(target_with_transaction, cloned)
        lock.lock_shipment(shipment_oid, transaction_number, user_id)
        record_clone_activity(
            shipment_oid, transaction_number, source_transaction, user_id
        )
        results.append(CloneTargetResult(shipment_oid, transaction_number, True))
    return results


def merge_existing_header(
    existing: Mapping[str, Any],
    incoming: Mapping[str, Any],
    normalize_eta: Callable[[Any], Any] | None = None,
) -> dict[str, Any]:
    """Apply legacy blank/zero preservation and delegate ETA timezone conversion."""
    merged = dict(incoming)
    for field in PRESERVE_IF_EMPTY_FIELDS:
        value = incoming.get(field)
        empty = _is_empty(value) or (
            field == "TOTAL_VALUE_DUTY_AMT" and value == 0
        ) or (field == "TRANSACTION_NBR" and value in (0, "0"))
        if empty and field in existing:
            merged[field] = existing[field]
    if not _is_empty(merged.get("ETA_TMSTP")) and normalize_eta is not None:
        merged["ETA_TMSTP"] = normalize_eta(merged["ETA_TMSTP"])
    return merged


def merge_broker_contact(
    existing: Mapping[str, Any] | None, incoming: Mapping[str, Any]
) -> dict[str, Any]:
    """Build the shipment-party type A contact record without touching other parties."""
    merged = dict(existing or {})
    merged["SHIPMENT_PARTY_TYPE_CD"] = "A"
    for field in (
        "CONTACT_NM",
        "CONTACT_PHONE_NBR",
        "FAX_NBR",
        "EMAIL_NM",
        "PREF_CONT_MTHD_CD",
    ):
        if field in incoming:
            merged[field] = incoming[field]
    return merged


def _add_missing_issue(
    issues: list[ValidationIssue], requirement: str, field: str, value: Any
) -> None:
    if _is_empty(value):
        issues.append(ValidationIssue(requirement, field, f"{field} is required"))


def _party_type(parties: Iterable[Mapping[str, Any]], party_type: str) -> Mapping[str, Any] | None:
    return next(
        (
            party
            for party in parties
            if str(party.get("SHIPMENT_PARTY_TYPE_CD", "")).upper() == party_type
        ),
        None,
    )


def _address_line_1(
    party: Mapping[str, Any] | None,
    address_lines: Mapping[Any, Sequence[str]] | None,
) -> Any:
    if party is None:
        return None
    direct = party.get("ADDRESS_LINE_1")
    if not _is_empty(direct):
        return direct
    if address_lines is None:
        return None
    lines = address_lines.get(party.get("SHIPMENT_PARTY_OID_NBR"), ())
    return next(iter(lines), None)


def _validate_party(
    issues: list[ValidationIssue],
    party: Mapping[str, Any] | None,
    address_lines: Mapping[Any, Sequence[str]] | None,
    party_label: str,
    valid_codes: Mapping[str, set[str]] | None,
    cfia_importer: bool = False,
) -> None:
    if party is None:
        issues.append(
            ValidationIssue("IID-05", party_label, f"{party_label} party is required")
        )
        return
    for key, label in (
        ("COMPANY_NM", "name"),
        ("CITY_NM", "city"),
        ("COUNTRY_CD", "country"),
        ("BUSINESS_NBR", "business number"),
        ("CONTACT_NM", "contact name"),
        ("CONTACT_PHONE_NBR", "contact phone"),
    ):
        _add_missing_issue(
            issues, "IID-05", f"{party_label} {label}", party.get(key)
        )
    _add_missing_issue(
        issues,
        "IID-05",
        f"{party_label} address line 1",
        _address_line_1(party, address_lines),
    )

    country = str(party.get("COUNTRY_CD") or "").upper()
    if country in {"US", "CA"}:
        _add_missing_issue(issues, "IID-05", f"{party_label} state", party.get("STATE_CD"))
        _add_missing_issue(issues, "IID-05", f"{party_label} postal code", party.get("POSTAL_CD"))
    if cfia_importer and _is_empty(party.get("FAX_NBR")) and _is_empty(party.get("EMAIL_NM")):
        issues.append(
            ValidationIssue("IID-05", "Importer contact", "CFIA shipments require importer fax or email")
        )
    email = party.get("EMAIL_NM")
    if not _is_empty(email) and not _EMAIL_RE.fullmatch(str(email).strip()):
        issues.append(ValidationIssue("IID-05", f"{party_label} email", "email address is invalid"))
    _validate_code(issues, valid_codes, "country", party.get("COUNTRY_CD"), party_label)
    if country in {"US", "CA"}:
        _validate_code(issues, valid_codes, "state", party.get("STATE_CD"), party_label)


def _validate_code(
    issues: list[ValidationIssue],
    valid_codes: Mapping[str, set[str]] | None,
    code_type: str,
    value: Any,
    context: str,
) -> None:
    if _is_empty(value):
        return
    if valid_codes is None or code_type not in valid_codes:
        issues.append(
            ValidationIssue(
                "IID-05",
                f"{context} {code_type}",
                f"{code_type} reference data is unavailable",
            )
        )
    elif str(value).upper() not in {str(code).upper() for code in valid_codes[code_type]}:
        issues.append(
            ValidationIssue(
                "IID-05", f"{context} {code_type}", f"{value!r} is not a valid {code_type} code"
            )
        )


def validate_common(
    header: Mapping[str, Any],
    parties: Sequence[Mapping[str, Any]],
    commodities: Sequence[Mapping[str, Any]],
    manufacturers: Sequence[Mapping[str, Any]],
    pga_indicators: Sequence[Mapping[str, Any]],
    address_lines: Mapping[Any, Sequence[str]] | None = None,
    valid_codes: Mapping[str, set[str]] | None = None,
    agency_validators: Mapping[
        str, Callable[[Mapping[str, Any], Sequence[Mapping[str, Any]]], Iterable[str]]
    ] | None = None,
) -> list[ValidationIssue]:
    """Run common critical validation and require explicit validators for every PGA."""
    issues: list[ValidationIssue] = []
    for field, label in (
        ("ETA_TMSTP", "ETA"),
        ("EXPORT_COUNTRY_CD", "export country"),
        ("DOCUMENT_SOURCE_CD", "document source"),
        ("BROKER_CONTACT_NM", "broker contact name"),
    ):
        _add_missing_issue(issues, "IID-05", label, header.get(field))
    if header.get("TOTAL_VALUE_DUTY_AMT") in (None, 0, Decimal(0), "0"):
        issues.append(ValidationIssue("IID-05", "shipment value", "shipment value must be nonzero"))
    if str(header.get("EXPORT_COUNTRY_CD") or "").upper() == "US":
        _add_missing_issue(issues, "IID-05", "export state", header.get("EXPORT_STATE_CD"))
    _validate_code(issues, valid_codes, "country", header.get("EXPORT_COUNTRY_CD"), "export")
    if str(header.get("EXPORT_COUNTRY_CD") or "").upper() == "US":
        _validate_code(issues, valid_codes, "state", header.get("EXPORT_STATE_CD"), "export")

    importer = _party_type(parties, "I")
    vendor = _party_type(parties, "S")
    broker = _party_type(parties, "A")
    pga_codes = {
        str(row.get("PGA_CD", "")).upper()
        for row in pga_indicators
        if not _is_empty(row.get("PGA_CD"))
    }
    _validate_party(
        issues, importer, address_lines, "Importer", valid_codes, cfia_importer="CFIA" in pga_codes
    )
    _validate_party(issues, vendor, address_lines, "Vendor", valid_codes)
    if broker is None:
        issues.append(ValidationIssue("IID-05", "Broker contact", "broker party type A is required"))
    else:
        _add_missing_issue(
            issues, "IID-05", "Broker fax", broker.get("FAX_NBR")
        )
        email = broker.get("EMAIL_NM")
        if not _is_empty(email) and not _EMAIL_RE.fullmatch(str(email).strip()):
            issues.append(ValidationIssue("IID-05", "Broker email", "email address is invalid"))

    for index, commodity in enumerate(commodities, start=1):
        prefix = f"Commodity {index}"
        required_fields = (
            ("COMMODITY_DESC", "description"),
            ("HARMONIZED_TARIFF_NBR", "HS code"),
            ("UNIT_AMT", "unit value"),
            ("TOTAL_VALUE_AMT", "total value"),
            ("TOTAL_CAD_VAL_AMT", "CAD total"),
            ("COMMODITY_CURRENCY_CD", "currency"),
            ("UNIT_QTY", "quantity"),
            ("QUANITY_UOM_CD", "quantity UOM"),
            ("COMMODITY_WGT", "weight"),
            ("WGT_TYPE_CD", "weight type"),
            ("WEIGHT_ATTRIBUTE_CD", "weight attribute"),
            ("ORIGIN_COUNTRY_CD", "origin country"),
        )
        for key, label in required_fields:
            value = commodity.get(key)
            _add_missing_issue(issues, "IID-05", f"{prefix} {label}", value)
            if label in {"unit value", "total value", "CAD total"} and value in (0, Decimal(0), "0"):
                issues.append(ValidationIssue("IID-05", f"{prefix} {label}", f"{label} must be nonzero"))
        if _is_empty(commodity.get("EXCHANGE_RATE_PCT")) or commodity.get("EXCHANGE_RATE_PCT") in (0, "0"):
            issues.append(ValidationIssue("IID-05", f"{prefix} exchange rate", "currency exchange rate must be nonzero"))
        if str(commodity.get("ORIGIN_COUNTRY_CD") or "").upper() == "US":
            _add_missing_issue(issues, "IID-05", f"{prefix} origin state", commodity.get("ORIGIN_STATE_CD"))
        if str(commodity.get("SOURCE_COUNTRY_CD") or "").upper() == "US":
            _add_missing_issue(issues, "IID-05", f"{prefix} source state", commodity.get("SOURCE_STATE_CD"))
        for code_type, key in (
            ("country", "ORIGIN_COUNTRY_CD"),
            ("country", "SOURCE_COUNTRY_CD"),
            ("state", "ORIGIN_STATE_CD"),
            ("state", "SOURCE_STATE_CD"),
        ):
            _validate_code(issues, valid_codes, code_type, commodity.get(key), prefix)

    pga_keys = {
        (
            row.get("TRANSACTION_NBR"),
            str(row.get("INVOICE_NBR")),
            row.get("SEQUENCE_NBR"),
        )
        for row in pga_indicators
    }
    for manufacturer in manufacturers:
        key = (
            manufacturer.get("TRANSACTION_NBR"),
            str(manufacturer.get("INVOICE_NBR")),
            manufacturer.get("SEQUENCE_NBR"),
        )
        if key not in pga_keys:
            issues.append(
                ValidationIssue(
                    "IID-05",
                    "manufacturer",
                    "manufacture information requires a PGA indicator for its commodity",
                )
            )

    for pga_code in sorted(pga_codes):
        validator = (agency_validators or {}).get(pga_code)
        if validator is None:
            issues.append(
                ValidationIssue(
                    "IID-06",
                    pga_code,
                    f"{pga_code} agency validator is not configured; transmission is blocked",
                )
            )
            continue
        for message in validator(header, commodities):
            issues.append(ValidationIssue("IID-06", pga_code, str(message)))
    return issues


def validate_transaction(
    session: Any,
    transaction_number: Any,
    agency_validators: Mapping[
        str, Callable[[Mapping[str, Any], Sequence[Mapping[str, Any]]], Iterable[str]]
    ] | None = None,
) -> list[ValidationIssue]:
    """Load the application-keyed IID rows and validate them before transmission."""
    header_row = (
        session.query(models.IIDSHIPMENT)
        .filter(models.IIDSHIPMENT.TRANSACTION_NBR == transaction_number)
        .one_or_none()
    )
    if header_row is None:
        return [
            ValidationIssue(
                "IID-05", "IID shipment", "declaration header was not found"
            )
        ]
    shipment_row = (
        session.query(models.SHIPMENT)
        .filter(models.SHIPMENT.TRANSACTION_NBR == transaction_number)
        .one_or_none()
    )
    parties = []
    address_lines: dict[Any, list[str]] = {}
    if shipment_row is not None:
        party_rows = (
            session.query(models.SHIPMENTPARTY)
            .filter(
                models.SHIPMENTPARTY.LOCAL_SHIPMENT_OID_NBR
                == shipment_row.LOCAL_SHIPMENT_OID_NBR
            )
            .all()
        )
        for party in party_rows:
            party_data = _model_values(party)
            parties.append(party_data)
            lines = (
                session.query(models.PARTYADDRLINE)
                .filter(
                    models.PARTYADDRLINE.SHIPMENT_PARTY_OID_NBR
                    == party.SHIPMENT_PARTY_OID_NBR
                )
                .order_by(models.PARTYADDRLINE.SEQUENCE_NBR)
                .all()
            )
            address_lines[party.SHIPMENT_PARTY_OID_NBR] = [
                line.ADDRESS_DESC for line in lines
            ]

    commodities = (
        session.query(models.IIDCOMMODITY)
        .filter(models.IIDCOMMODITY.TRANSACTION_NBR == transaction_number)
        .all()
    )
    manufacturers = (
        session.query(models.IIDCOMMODITYMANUFACTURE)
        .filter(models.IIDCOMMODITYMANUFACTURE.TRANSACTION_NBR == transaction_number)
        .all()
    )
    pga_indicators = (
        session.query(models.IIDPGAINDICATOR)
        .filter(models.IIDPGAINDICATOR.TRANSACTION_NBR == transaction_number)
        .all()
    )
    code_rows = session.query(models.MASTERCODEDEF).all()
    valid_codes: dict[str, set[str]] = {
        "country": {
            str(row.CLASSIFY_CD).upper()
            for row in code_rows
            if row.MASTER_CD_DESC == "COUNTRY_CODE" and row.CLASSIFY_CD
        },
        "state": {
            str(row.CLASSIFY_CD).upper()
            for row in code_rows
            if row.MASTER_CD_DESC == "STATE_CODE" and row.CLASSIFY_CD
        },
    }
    return validate_common(
        _model_values(header_row),
        parties,
        [_model_values(row) for row in commodities],
        [_model_values(row) for row in manufacturers],
        [_model_values(row) for row in pga_indicators],
        address_lines,
        valid_codes,
        agency_validators,
    )


def _model_values(row: Any) -> dict[str, Any]:
    return {
        attribute.key: getattr(row, attribute.key)
        for attribute in type(row).__mapper__.column_attrs
    }


def require_transmission_allowed(
    payload: str | bytes | None,
    current_status: str | None,
    issues: Sequence[ValidationIssue],
    publish: Callable[[str | bytes], Any],
    hold: Callable[[str | bytes, Any], Any],
    *,
    delay_minutes: int = 0,
    is_queued: bool = False,
    shipment_oid: Any = None,
) -> Any:
    """Gate an outbound AIM message; external delivery is always delegated."""
    if payload is None or not payload.strip():
        raise ValueError("empty AIM message cannot be published")
    if current_status == SUBMITTED_STATUS_CODE:
        raise ValueError("already-submitted IID cannot be published")
    critical = [issue for issue in issues if issue.critical]
    if critical:
        raise TransmissionBlocked(critical)
    if delay_minutes > 0 and is_queued:
        if shipment_oid is None:
            raise ValueError("delayed IID messages require shipment metadata")
        return hold(payload, shipment_oid)
    return publish(payload)


def normalize_aim_text(value: str) -> str:
    """Apply the legacy AIM ASCII, namespace, encoding, and INCOMMA substitutions."""
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    old_root = '<tns:AIMRequestMessage xmlns:ns0="http://www.example.org/IIDNew">'
    new_root = (
        '<tns:AIMRequestMessage xsi:schemaLocation="http://www.example.org/IIDNew'
        '../../resources/AimRequest.xsd" xmlns:xs="http://www.w3.org/2001/XMLSchema" '
        'xmlns:tns="http://www.example.org/IIDNew" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
    )
    return (
        normalized.replace(old_root, new_root)
        .replace("ns0:", "tns:")
        .replace("UTF-8", "US-ASCII")
        .replace("INCOMMA", ",")
    )


def submit_aim(
    declaration: Mapping[str, Any],
    current_status: str | None,
    issues: Sequence[ValidationIssue],
    builder: AimMessageBuilder,
    publish: Callable[[str], Any],
    hold: Callable[[str, Any], Any],
    *,
    delay_minutes: int = 0,
    is_queued: bool = False,
    shipment_oid: Any = None,
) -> Any:
    """Build and gate an AIM payload, delegating queue or delayed delivery."""
    payload = builder.build(declaration)
    if not isinstance(payload, str):
        raise TypeError("AIM message builder must return text")
    normalized_payload = normalize_aim_text(payload)
    return require_transmission_allowed(
        normalized_payload,
        current_status,
        issues,
        publish,
        hold,
        delay_minutes=delay_minutes,
        is_queued=is_queued,
        shipment_oid=shipment_oid,
    )


def transmit_avs(payload: Mapping[str, Any], gateway: AgencyGateway) -> Any:
    """Delegate AVS transmission to an injected integration adapter."""
    return gateway.transmit(payload)


def transmit_cbsa(payload: Mapping[str, Any], gateway: AgencyGateway) -> Any:
    """Delegate CBSA/B3 transmission to an injected integration adapter."""
    return gateway.transmit(payload)


def notify_clearance(payload: Mapping[str, Any], gateway: ClearanceGateway) -> Any:
    """Delegate CABRK or SEP/EOPS notification to an injected adapter."""
    return gateway.notify(payload)


def map_notice_status(notice_code: str | None) -> str | None:
    """Map known CBSA status reason codes; unknown codes remain unmapped."""
    return NOTICE_STATUS_MAP.get(str(notice_code or "").strip())


def map_acknowledgement(function_code: str | None) -> str | None:
    return ACK_FUNCTION_MAP.get(str(function_code or "").strip())


def apply_notice_status(
    shipment: dict[str, Any],
    notice_code: str | None,
    status_codes: Mapping[str, str],
    record_activity: Callable[[Any, str], None],
) -> bool:
    """Apply a known notice using the caller's master-code mapping; unknown values fail closed."""
    status_name = map_notice_status(notice_code)
    if status_name is None:
        return False
    status_code = status_codes.get(status_name)
    if status_code is None:
        raise KeyError(f"status-code reference is missing for {status_name}")
    shipment["IID_CLASSIFY_CD"] = status_code
    record_activity(shipment.get("LOCAL_SHIPMENT_OID_NBR"), status_name)
    return True


def is_release_error(
    *,
    is_lvs_shipment: bool,
    broker_code: str | None,
    incoming_transaction: str | int | None,
    shipment_transaction: str | int | None,
    fedex_broker_codes: set[str],
    fedex_security_prefix: str,
) -> bool:
    """Apply the legacy RLSEERR checks without relying on unsafe short substrings."""
    if is_lvs_shipment or _is_empty(broker_code):
        return True
    if (
        incoming_transaction not in (None, "", 0, "0")
        and shipment_transaction not in (None, "", 0, "0")
        and str(incoming_transaction) != str(shipment_transaction)
    ):
        return True
    transaction = str(incoming_transaction or "")
    return (
        bool(transaction)
        and broker_code.upper() in {code.upper() for code in fedex_broker_codes}
        and not transaction.startswith(fedex_security_prefix)
    )


def apply_release_pending_without_iid(
    shipment: dict[str, Any],
    has_iid: bool,
    record_activity: Callable[[Any, str], None],
) -> bool:
    """Clear IID linkage for a release-pending notice when no IID exists."""
    if has_iid:
        return False
    shipment["TRANSACTION_NBR"] = None
    shipment["IID_FLG"] = "N"
    record_activity(
        shipment.get("LOCAL_SHIPMENT_OID_NBR"), "release_pending_without_iid"
    )
    return True


def apply_negative_acknowledgement(
    shipment: dict[str, Any],
    function_code: str | None,
    error_codes: Iterable[str],
    status_codes: Mapping[str, str],
    update_rejection_control: Callable[[Any], None],
    add_rpp_intercept: Callable[[Any], None],
    add_rejection_comment: Callable[[Any], None],
    notify_sep_eops: Callable[[Any], None],
    record_activity: Callable[[Any, str], None],
) -> bool:
    """Persist rejection state and the I03 side effects through explicit boundaries."""
    if map_acknowledgement(function_code) != "negative_application_acknowledgement":
        return False
    status_code = status_codes.get("rejected")
    if status_code is None:
        raise KeyError("status-code reference is missing for rejected")
    shipment_oid = shipment.get("LOCAL_SHIPMENT_OID_NBR")
    shipment["IID_CLASSIFY_CD"] = status_code
    update_rejection_control(shipment_oid)
    if "I03" in set(error_codes):
        add_rpp_intercept(shipment_oid)
        add_rejection_comment(shipment_oid)
        notify_sep_eops(shipment_oid)
    record_activity(shipment_oid, "negative_application_acknowledgement")
    return True


def should_process_document_notice(
    document_name_prefix: str | None,
    *,
    is_carrier_status: bool = False,
    notice_code: str | None = None,
    is_hvs: bool = False,
    is_csa: bool = False,
    eligible_origin: bool = False,
) -> bool:
    """Apply release-prefix rules while always allowing carrier status notices."""
    if is_carrier_status:
        return True
    prefix = str(document_name_prefix or "").upper()
    if prefix in {"R", "M", "Z"}:
        return True
    return (
        prefix == "A"
        and notice_code == "0016"
        and is_hvs
        and is_csa
        and eligible_origin
    )


def resolve_inbound_shipment(
    tracking_number: str,
    transaction_number: Any | None,
    *,
    by_tracking_and_transaction: Callable[[str, Any], Any | None],
    by_tracking: Callable[[str], Any | None],
    latest_by_awb: Callable[[str], Any | None],
    by_cargo_control: Callable[[str], Any | None],
    tracking_for_shipment: Callable[[Any], str | None],
    current_transaction_number: Any | None = None,
    is_release_notice: bool = False,
) -> ShipmentResolution:
    """Resolve direct tracking, TNT suffixes, AWB, then cargo-control fallbacks."""
    tracking = tracking_number.strip()
    oid = None

    def try_tracking(candidate: str) -> Any | None:
        if transaction_number not in (None, "", 0, "0"):
            match = by_tracking_and_transaction(candidate, transaction_number)
            if match:
                return match
        return by_tracking(candidate)

    if len(tracking) == 9:
        for suffix in ("01", "02"):
            oid = try_tracking(tracking + suffix)
            if oid:
                tracking += suffix
                break
    else:
        if transaction_number not in (None, "", 0, "0"):
            oid = by_tracking_and_transaction(tracking, transaction_number)
            if not oid:
                oid = latest_by_awb(tracking)
        else:
            oid = latest_by_awb(tracking)

    if not oid:
        oid = by_cargo_control(tracking)
        if oid:
            tracking = tracking_for_shipment(oid) or tracking

    resolved_transaction = transaction_number
    if oid and resolved_transaction in (None, "", 0, "0"):
        resolved_transaction = current_transaction_number
    should_persist = bool(
        oid
        and is_release_notice
        and transaction_number not in (None, "", 0, "0")
        and current_transaction_number in (None, "", 0, "0")
    )
    return ShipmentResolution(oid, tracking, resolved_transaction, should_persist)


def is_timeout_due(
    etl_timestamp: str | datetime | None,
    now: datetime,
    *,
    status_code: str | None,
    timeout_minutes: int = DEFAULT_TIMEOUT_MINUTES,
) -> bool:
    if status_code != SUBMITTED_STATUS_CODE or etl_timestamp is None:
        return False
    if isinstance(etl_timestamp, str):
        timestamp = datetime.fromisoformat(etl_timestamp.replace("Z", "+00:00"))
    else:
        timestamp = etl_timestamp
    if timestamp.tzinfo is None and now.tzinfo is not None:
        timestamp = timestamp.replace(tzinfo=now.tzinfo)
    elif timestamp.tzinfo is not None and now.tzinfo is None:
        now = now.replace(tzinfo=timestamp.tzinfo)
    return timestamp < now - timedelta(minutes=timeout_minutes)


def apply_timeout(
    shipment: dict[str, Any],
    iid_header: Mapping[str, Any],
    now: datetime,
    record_timeout_activity: Callable[[Any, Any], None],
    *,
    timeout_minutes: int = DEFAULT_TIMEOUT_MINUTES,
) -> bool:
    if not is_timeout_due(
        _value(iid_header, "ETL_TMSTP"),
        now,
        status_code=str(shipment.get("IID_CLASSIFY_CD") or ""),
        timeout_minutes=timeout_minutes,
    ):
        return False
    shipment["IID_CLASSIFY_CD"] = TIMEOUT_STATUS_CODE
    record_timeout_activity(shipment.get("LOCAL_SHIPMENT_OID_NBR"), shipment.get("TRANSACTION_NBR"))
    return True


def run_timeout_scan(
    session: Any,
    now: datetime,
    record_timeout_activity: Callable[[Any, Any], None],
    *,
    timeout_minutes: int = DEFAULT_TIMEOUT_MINUTES,
) -> list[Any]:
    """Apply one timeout batch; deployment must invoke it on the legacy five-minute cadence."""
    rows = (
        session.query(models.SHIPMENT, models.IIDSHIPMENT)
        .join(
            models.IIDSHIPMENT,
            models.SHIPMENT.TRANSACTION_NBR == models.IIDSHIPMENT.TRANSACTION_NBR,
        )
        .filter(models.SHIPMENT.IID_CLASSIFY_CD == SUBMITTED_STATUS_CODE)
        .all()
    )
    timed_out = []
    for shipment, iid_header in rows:
        if is_timeout_due(
            iid_header.ETL_TMSTP,
            now,
            status_code=shipment.IID_CLASSIFY_CD,
            timeout_minutes=timeout_minutes,
        ):
            shipment.IID_CLASSIFY_CD = TIMEOUT_STATUS_CODE
            record_timeout_activity(
                shipment.LOCAL_SHIPMENT_OID_NBR, shipment.TRANSACTION_NBR
            )
            timed_out.append(shipment.LOCAL_SHIPMENT_OID_NBR)
    return timed_out


def set_release_date(
    header: dict[str, Any],
    notice_code: str | None,
    release_timestamp: str | None,
    *,
    is_rmd_release: bool = False,
) -> bool:
    """Persist a normalized date only for IID/RMD release notice types."""
    if (
        str(notice_code or "").upper() not in RELEASE_NOTICE_TYPES
        and not is_rmd_release
    ) or _is_empty(release_timestamp):
        return False
    value = release_timestamp.strip()
    try:
        if re.fullmatch(r"\d{14}", value):
            parsed = datetime.strptime(value, "%Y%m%d%H%M%S")
        else:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"unrecognized release timestamp: {release_timestamp!r}") from exc
    header["RELEASE_DATE"] = parsed.strftime("%Y%m%d")
    return True


def update_release_date(
    session: Any,
    local_shipment_oid: Any,
    notice_code: str | None,
    release_timestamp: str | None,
    *,
    is_rmd_release: bool = False,
) -> bool:
    """Update the latest shipment-header integration row for a release notice."""
    header: dict[str, Any] = {}
    if not set_release_date(
        header,
        notice_code,
        release_timestamp,
        is_rmd_release=is_rmd_release,
    ):
        return False
    shipment_header = (
        session.query(models.DTSHIPMENTHEADER)
        .filter(
            models.DTSHIPMENTHEADER.LOCAL_SHIPMENT_OID_NBR == local_shipment_oid
        )
        .order_by(models.DTSHIPMENTHEADER.VERSION_NBR.desc())
        .first()
    )
    if shipment_header is None:
        raise LookupError(
            f"shipment header not found for release date update: {local_shipment_oid}"
        )
    shipment_header.RELEASE_DATE = header["RELEASE_DATE"]
    return True


def persist_activity_with_retry(
    persist: Callable[[str, str], None], user_id: str, description: str
) -> None:
    """Apply legacy field bounds and retry activity persistence once, surfacing failure."""
    bounded_user = user_id[:10]
    bounded_description = description[:80]
    try:
        persist(bounded_user, bounded_description)
    except Exception:
        persist(bounded_user, bounded_description)


def declare_logic() -> None:
    """Keep this service module compatible with the project's discovery loader."""


