from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Task, Notification, AuditLog

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Company", {"fields": ("role", "description", "department")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Company", {"fields": ("role", "description", "department")}),)

admin.site.register(Task)
admin.site.register(Notification)
admin.site.register(AuditLog)
