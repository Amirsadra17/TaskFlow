from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from taskflow.models import Task, Notification

User = get_user_model()

class Command(BaseCommand):
    help = "Create fictional 17-person company demo data."

    def handle(self, *args, **options):
        # Idempotent: existing users are left unchanged.
        people = [
            ("root", "super_admin", "Avery", "Stone"),
            ("admin01", "admin", "Jordan", "Lee"),
            ("admin02", "admin", "Morgan", "Reed"),
            ("admin03", "admin", "Taylor", "Brooks"),
            ("admin04", "admin", "Casey", "Wright"),
            ("admin05", "admin", "Riley", "Carter"),
            ("admin06", "admin", "Quinn", "Hayes"),
        ]
        for i in range(1, 11):
            people.append((f"employee{i:02d}", "employee",
                           ["Alex", "Jamie", "Cameron", "Drew", "Sam",
                            "Robin", "Skyler", "Charlie", "Ari", "Parker"][i-1],
                           ["Miller", "Wilson", "Moore", "Taylor", "Anderson",
                            "Thomas", "Jackson", "White", "Harris", "Martin"][i-1]))
        created = []
        for username, role, first, last in people:
            user, was_created = User.objects.get_or_create(
                username=username,
                defaults={
                    "role": role, "first_name": first, "last_name": last,
                    "email": f"{username}@taskflow.example",
                    "department": "Operations" if role != "super_admin" else "Executive",
                    "description": f"Demo {role.replace('_', ' ')} account."
                }
            )
            if was_created:
                user.set_password("TaskFlowDemo2026!")
                user.save()
                created.append(username)
        # Seed a few tasks once, assigned only to employees.
        if not Task.objects.exists():
            root = User.objects.get(username="root")
            sample_tasks = [
                ("Prepare weekly report", "Collect team progress and prepare the weekly report.", "employee01", "high"),
                ("Review onboarding checklist", "Check that the new starter documentation is complete.", "employee02", "medium"),
                ("Update customer FAQ", "Review and update the customer-facing FAQ.", "employee03", "low"),
                ("Test task dashboard", "Run a manual test of the task dashboard and report issues.", "employee04", "urgent"),
            ]
            for title, desc, assignee, priority in sample_tasks:
                task = Task.objects.create(title=title, description=desc, created_by=root,
                                           assigned_to=User.objects.get(username=assignee),
                                           priority=priority)
                Notification.objects.create(recipient=task.assigned_to, task=task,
                                             message=f'New task assigned: "{title}"')
        self.stdout.write(self.style.SUCCESS(
            f"Company demo data ready. Newly created users: {', '.join(created) if created else 'none'}"
        ))
        self.stdout.write("All demo accounts use password: TaskFlowDemo2026!")
