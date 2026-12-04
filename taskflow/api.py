from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from .models import Task, Notification, AuditLog
from .serializers import UserSerializer, UserCreateSerializer, TaskSerializer, NotificationSerializer
from .services import can_manage_employee, create_task, set_task_status

User = get_user_model()

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        actor = self.request.user
        if actor.role == User.Role.SUPER_ADMIN:
            return User.objects.all().order_by("id")
        if actor.role == User.Role.ADMIN:
            return User.objects.filter(role=User.Role.EMPLOYEE).order_by("id")
        return User.objects.filter(id=actor.id)

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        return UserSerializer

    def create(self, request, *args, **kwargs):
        if request.user.role not in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            raise PermissionDenied("Only admins can add employees.")
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        AuditLog.objects.create(actor=request.user, action="user_created",
                                target_type="User", target_id=user.id)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

    def perform_update(self, serializer):
        target = self.get_object()
        if not can_manage_employee(self.request.user, target):
            raise PermissionDenied("You cannot edit this user.")
        # Role is read-only here. Only the dedicated super-admin action can change it.
        serializer.save()

    def perform_destroy(self, instance):
        if not can_manage_employee(self.request.user, instance):
            raise PermissionDenied("You cannot deactivate this user.")
        if instance.role == User.Role.SUPER_ADMIN:
            raise PermissionDenied("The Super Admin cannot be deactivated.")
        instance.is_active = False
        instance.save(update_fields=["is_active"])
        AuditLog.objects.create(actor=self.request.user, action="user_deactivated",
                                target_type="User", target_id=instance.id)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        target = self.get_object()
        if not can_manage_employee(request.user, target):
            raise PermissionDenied("You cannot activate this user.")
        target.is_active = True
        target.save(update_fields=["is_active"])
        return Response({"status": "activated"})

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def change_role(self, request, pk=None):
        if request.user.role != User.Role.SUPER_ADMIN:
            raise PermissionDenied("Only the Super Admin can change roles.")
        target = self.get_object()
        new_role = request.data.get("role")
        # There must remain exactly one Super Admin; the role cannot be reassigned.
        valid = [User.Role.ADMIN, User.Role.EMPLOYEE]
        if new_role not in valid:
            raise ValidationError({"role": "Only Admin and Employee roles can be assigned here."})
        if target.id == request.user.id:
            raise PermissionDenied("You cannot change your own role.")
        if target.role == User.Role.SUPER_ADMIN:
            raise PermissionDenied("The Super Admin account is protected.")
        target.role = new_role
        target.save(update_fields=["role"])
        AuditLog.objects.create(actor=request.user, action="role_changed",
                                target_type="User", target_id=target.id,
                                details={"new_role": new_role})
        return Response(UserSerializer(target).data)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        actor = self.request.user
        qs = Task.objects.select_related("created_by", "assigned_to")
        if actor.role == User.Role.SUPER_ADMIN:
            return qs
        if actor.role == User.Role.ADMIN:
            return qs.filter(created_by=actor)
        return qs.filter(assigned_to=actor)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        task = create_task(request.user, data)
        return Response(self.get_serializer(task).data, status=status.HTTP_201_CREATED)

    def perform_update(self, serializer):
        task = self.get_object()
        if self.request.user.role not in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            raise PermissionDenied("Only admins can edit tasks.")
        if self.request.user.role == User.Role.ADMIN and task.created_by_id != self.request.user.id:
            raise PermissionDenied("You can only edit tasks you created.")
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user.role not in (User.Role.ADMIN, User.Role.SUPER_ADMIN):
            raise PermissionDenied("Only admins can delete tasks.")
        if self.request.user.role == User.Role.ADMIN and instance.created_by_id != self.request.user.id:
            raise PermissionDenied("You can only delete tasks you created.")
        AuditLog.objects.create(actor=self.request.user, action="task_deleted",
                                target_type="Task", target_id=instance.id)
        instance.delete()

    @action(detail=True, methods=["post"])
    def accept(self, request, pk=None):
        task = self.get_object()
        set_task_status(request.user, task, Task.Status.ACCEPTED)
        return Response(self.get_serializer(task).data)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        task = self.get_object()
        set_task_status(request.user, task, Task.Status.IN_PROGRESS)
        return Response(self.get_serializer(task).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        task = self.get_object()
        set_task_status(request.user, task, Task.Status.COMPLETED)
        return Response(self.get_serializer(task).data)


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save(update_fields=["is_read"])
        return Response({"status": "read"})


from rest_framework.views import APIView

class CurrentProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)
