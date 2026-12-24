from database import models
from timers.system.deadline_timer import DeadlineTimer

Task = models.SysTaskOrderApproval


def declare_timers():
    """ If an approval is not decided in time, it is escalated to the sales director, with 2 more days
    (logic/logic_discovery/order_to_cash/order_approval.py). """
    DeadlineTimer(name="approval_escalation", every="1h",
                  table=Task, deadline="respond_by",
                  condition=lambda q: q.filter(Task.task_status.in_(['Queued', 'Claimed']), Task.escalated_on == None),
                  action="escalate", action_attribute="task_action",
                  description="Approvals not decided by their Respond By date: escalate to the sales director")
