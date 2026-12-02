# order_entry: Code Inventory

Citation base: `samples/modernization/projects/demo_eai_legacy/`

## Legacy code behind each requirement

| Req | Legacy | Lines |
|---|---|---|
| R1 Item unit price copied | `app/logic.py` 34–35 | 2 |
| R2 Item amount | `app/logic.py` 36 | 1 |
| R3 Order amount total | `app/logic.py` 37–39, 52–54, 70–75, 86–90 | 17 |
| R4 Order delete cascades | `app/logic.py` 55–58 | 4 |
| R5 Parent must exist | `app/logic.py` 31–33, 41–42 | 5 |
| R6 Customer balance | `app/logic.py` 45–47, 55–56, 67, 76–81, 86–90 | 17 |
| R7 Credit limit | `app/logic.py` 10–11, 50–51, 82–85; `app/api.py` 61–64 | 12 |
| R8 Shipping message | `app/logic.py` 48–49, 68–69, 91–115; `app/messaging.py` 1–29 | 58 |
| R9–R10 B2B intake and validation | `app/integration.py` 12–43; `app/api.py` 66–68, 137–140 | 39 |
| R11 Consumer | `app/integration.py` 46–63 | 18 |
| R12 Debug consume | `app/api.py` 142–150 | 9 |
| R13 Authentication | `app/api.py` 17, 44–55; `app/security.py` 1–37 | 50 |
| R14 Sales row filter | `app/security.py` 40–44; `app/api.py` 73–76 | 9 |
| (shared) dependency tracking and session plumbing | `app/logic.py` 1–9, 14–30, 61–63, 72 | ~30 |

## Outside writers

None. Every write path (REST, `POST /OrderB2B`, the Kafka consumer, `/consume_debug`) uses the same SQLAlchemy session
listeners, and no other program writes these tables. All writers are modernized together.

## System totals

| File | Lines | In scope |
|---|---|---|
| `app/logic.py` | 115 | all |
| `app/api.py` | 152 | all (REST mechanics replaced by the generated API) |
| `app/models.py` | 65 | all (replaced by generated models) |
| `app/integration.py` | 63 | all |
| `app/security.py` | 44 | all |
| `app/messaging.py` | 29 | all |
| `app/__main__.py` | 7 | all |
| `app/__init__.py` | 0 | - |
| **Total** | **475** | **100%** |
| `scripts/verify_kafka.py` | 85 | operations script, no logic |

## Scope appendix

6 of 6 tables; 147 of 147 lines of business logic; 475 of 475 lines of application code. The process is the whole
system (extraction.md STEP 1, "small system, one shot").
