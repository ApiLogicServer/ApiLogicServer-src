from logic_bank.logic_bank import Rule


def declare_logic():
    """Messages in sys_outbox are written only by the rules that send them (deferred=True), never through the API or the
    Admin App: whatever is Pending there is sent. Only for projects with a sys_outbox table; see
    integration/kafka/outbox.py, which writes the table directly, so this rule does not see it."""
    from integration.kafka import outbox
    for each_class in outbox.outbox_classes():
        Rule.constraint(validate=each_class, as_condition=lambda row: False,
                        error_msg="Messages are created by the rules that send them, not directly", name="outbox_by_rules_only")
