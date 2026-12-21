"""
Feature: Order Flow Dashboard

  Scenario: Show that orders are flowing
    Given orders arrive through the B2B API and the Kafka topic order_b2b
    When an operator opens the Admin App home page
    Then maintain daily totals of orders (count and total amount), and of order_b2b messages and B2B requests
         (received, processed, rejected, and not yet done)
    And chart the daily totals for the last 30 days, showing a day with no activity as zero
    And date each Order, message and request when it arrives
    And show current data each time the page is opened
"""
from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    """Order Flow Dashboard: daily totals in DailyFlow, keyed by the stamped CreatedOnDay of each Order, message and request."""
    # TODO retention: never purge the Orders, OrderB2bMessages or OrderB2bRequests these totals count: a delete adjusts
    #   the counts, so the history vanishes. To purge, clear payloads but keep the rows, or freeze closed days.
    Rule.count(derive=models.DailyFlow.order_count, as_count_of=models.Order, insert_parent=True)
    Rule.sum(derive=models.DailyFlow.order_amount, as_sum_of=models.Order.amount_total, insert_parent=True)

    Rule.count(derive=models.DailyFlow.message_received_count, as_count_of=models.OrderB2bMessage, insert_parent=True)
    Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True)
    Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True)
    Rule.formula(derive=models.DailyFlow.message_pending_count, as_expression=lambda row: (row.message_received_count or 0) - (row.message_processed_count or 0) - (row.message_rejected_count or 0))

    Rule.count(derive=models.DailyFlow.request_received_count, as_count_of=models.OrderB2bRequest, insert_parent=True)
    Rule.count(derive=models.DailyFlow.request_processed_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.is_processed == True, insert_parent=True)
    Rule.count(derive=models.DailyFlow.request_rejected_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.error_text is not None, insert_parent=True)
    Rule.formula(derive=models.DailyFlow.request_pending_count, as_expression=lambda row: (row.request_received_count or 0) - (row.request_processed_count or 0) - (row.request_rejected_count or 0))
