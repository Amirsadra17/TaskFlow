from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Task, Notification

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "email", "role",
                  "role_display", "description", "department", "is_active", "date_joined"]
        read_only_fields = ["id", "role", "role_display", "date_joined"]

class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=10)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "password",
                  "description", "department"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data, role=User.Role.EMPLOYEE)
        user.set_password(password)
        user.save()
        return user

class TaskSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.get_full_name", read_only=True)
    assigned_to_name = serializers.CharField(source="assigned_to.get_full_name", read_only=True)

    class Meta:
        model = Task
        fields = ["id", "title", "description", "created_by", "created_by_name",
                  "assigned_to", "assigned_to_name", "priority", "status",
                  "due_date", "created_at", "updated_at", "completed_at"]
        read_only_fields = ["id", "created_by", "created_by_name", "assigned_to_name",
                            "status", "created_at", "updated_at", "completed_at"]

    def validate_assigned_to(self, user):
        if user.role != User.Role.EMPLOYEE:
            raise serializers.ValidationError("Tasks can only be assigned to regular employees.")
        if not user.is_active:
            raise serializers.ValidationError("Cannot assign a task to an inactive user.")
        return user

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "message", "task", "is_read", "created_at"]
