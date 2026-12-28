"""
**Order Approval:**

3. If it is not decided in time, it is escalated to the sales director, with 2 more days.
"""
from database import models
from timers.system.deadline_timer import DeadlineTimer


def declare_timers():
    """Timers for Order Approval: escalate an approval task that is not decided by its respond_by."""
    Task = models.SysTaskOrderApproval
    DeadlineTimer(name="approval_escalation", every="1h", table=Task, deadline="respond_by",
                  condition=lambda q: q.filter(Task.task_status.in_(['Queued', 'Claimed']), Task.escalated_on == None),
                  action="escalate", action_attribute="task_action",
                  description="An approval task not decided by its Respond By goes to the sales director, with 2 more days")
