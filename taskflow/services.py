from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError
from .models import User, Task, Notification, AuditLog

def can_manage_employee(actor, target):
    if actor.role == User.Role.SUPER_ADMIN:
        return target.id != actor.id
    return actor.role == User.Role.ADMIN and target.role == User.Role.EMPLOYEE

def create_task(actor, data):
    if actor.role not in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
        raise PermissionDenied("You cannot create tasks.")
    assignee = data.get("assigned_to")
    if assignee.role != User.Role.EMPLOYEE or not assignee.is_active:
        raise ValidationError({"assigned_to": "Choose an active regular employee."})
    task = Task.objects.create(created_by=actor, **data)
    Notification.objects.create(
        recipient=assignee,
        task=task,
        message=f'New task assigned: "{task.title}"'
    )
    AuditLog.objects.create(actor=actor, action="task_created",
                            target_type="Task", target_id=task.id,
                            details={"assigned_to": assignee.username})
    return task

def set_task_status(actor, task, status):
    if task.assigned_to_id != actor.id:
        raise PermissionDenied("You can only update your own assigned tasks.")
    allowed = {
        Task.Status.PENDING: {Task.Status.ACCEPTED},
        Task.Status.ACCEPTED: {Task.Status.IN_PROGRESS, Task.Status.COMPLETED},
        Task.Status.IN_PROGRESS: {Task.Status.COMPLETED},
    }
    if status not in allowed.get(task.status, set()):
        raise ValidationError({"status": "This status transition is not allowed."})
    task.status = status
    if status == Task.Status.COMPLETED:
        task.completed_at = timezone.now()
    task.save()
    return task
