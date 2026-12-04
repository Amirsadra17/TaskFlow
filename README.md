# TaskFlow – Company Task Management System

TaskFlow is a full-stack task management application designed to simplify task assignment, employee collaboration, and workflow management within a company.

Built with Django, Django REST Framework, and a custom HTML, CSS, and JavaScript frontend, the application provides a centralized workspace where employees and administrators can manage tasks based on their roles and permissions.

## Features

### Authentication & User Management
- Secure user authentication and logout.
- Role-based access control.
- Employee profile management.
- User activation and deactivation.
- Employee creation, editing, and deletion.
- Hierarchical administrative permissions.

### Task Management
- Create, assign, edit, and delete tasks.
- Assign tasks to employees.
- Accept assigned tasks.
- Start and complete tasks.
- Track task statuses.
- Set task priorities and due dates.
- Separate active and completed tasks.

### Dashboard
- Personalized employee dashboards.
- Task statistics and progress tracking.
- Pending, in-progress, and completed task counters.
- Notifications for task-related activities.
- Employee directory for administrative users.

### Role-Based Permission System

TaskFlow uses three primary user roles:

| Role | Permissions |
|---|---|
| Employee | View assigned tasks, accept tasks, and update their task progress. |
| Admin | Manage employees and tasks within their authorized permission scope. |
| Super Admin | Full administrative control, including changing employee and admin permission levels. |

The Super Admin role is protected and cannot be reassigned through regular administrative operations.

## Technology Stack

### Backend
- Python
- Django
- Django REST Framework
- Django ORM
- SQLite

### Frontend
- HTML5
- CSS3
- JavaScript

### Security
- Django authentication system
- Password hashing
- CSRF protection
- Role-based permission checks

## Project Structure

```text
TaskFlow/
│
├── taskflow/
│   ├── management/
│   ├── migrations/
│   ├── static/
│   │   └── taskflow/
│   │       ├── app.js
│   │       └── styles.css
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── permissions.py
│   ├── services.py
│   ├── api.py
│   └── urls.py
│
├── taskflow_project/
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation & Setup

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
```

### 2. Navigate to the project directory

```bash
cd TaskFlow
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Create demo company accounts

```bash
python manage.py seed_company
```

### 8. Start the development server

```bash
python manage.py runserver
```

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

## Demo Accounts

The project includes a fictional 17-member company environment for development and testing.

| Role | Username |
|---|---|
| Super Admin | root |
| Administrators | admin01 – admin06 |
| Employees | employee01 – employee10 |

Demo password:

```text
TaskFlowDemo2026!
```

These credentials are intended exclusively for local development and testing. Change all demo passwords before any deployment.

## Database

TaskFlow uses SQLite by default.

The database is managed through Django ORM and can be configured for another supported database when needed.

The local SQLite database file should not be committed to version control.

## Development Goals

TaskFlow was developed as a practical full-stack project to explore:

- Django application architecture.
- REST API development.
- Object-oriented programming.
- Database modeling and relationships.
- CRUD operations.
- Authentication and authorization.
- Role-based access control.
- Frontend and backend integration.
- Software development workflows.

## Future Improvements

Potential future improvements include:

- Automated backend and API testing.
- More advanced notification functionality.
- Improved responsive design.
- Task filtering and searching.
- Activity history and audit improvements.
- Deployment and production configuration.
- PostgreSQL integration.

## Project Status

Educational project – Under Development.

This project is intended for learning, experimentation, and portfolio demonstration. Additional testing and security hardening are required before production use.

## Author

Developed as a personal full-stack development project.