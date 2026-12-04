from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        if not user.is_active:
            form.add_error(None, "This account is inactive.")
        else:
            login(request, user)
            return redirect("dashboard")
    return render(request, "taskflow/login.html", {"form": form})

@login_required
def dashboard(request):
    return render(request, "taskflow/dashboard.html")

@require_POST
@login_required
def logout_view(request):
    logout(request)
    return redirect("login")
