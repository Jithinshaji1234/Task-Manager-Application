from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms
from tasks.models import User, Task
from .forms import UserForm, TaskForm

def admin_login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        print(f"Trying to login username: {username}, password: {password}")
        user = authenticate(request, username=username, password=password)
        print(f"user found: {user}")

        if user:
            print("hereeeeeeeeeeeeeee")
            if user.is_admin():
                print("reaced here")
                login(request, user)
                if user.is_superadmin():
                    print("super")
                    return redirect('tasks_web:superadmin_dashboard')  # Use URL name
                return redirect('dashboard_admin')
        messages.error(request, "Invalid login or insufficient rights.")
    
    return render(request, "login.html")
@login_required
def admin_logout_view(request):
    logout(request)
    return redirect("tasks_web:admin_login")

@login_required
def superadmin_dashboard(request):
    if not request.user.is_superadmin():
        return redirect("dashboard_superadmin.html")
    users = User.objects.all().order_by("-date_joined")
    tasks = Task.objects.all().order_by("-created_at")
    return render(request, "dashboard_superadmin.html", {"users": users, "tasks": tasks})

@login_required
def admin_dashboard(request):
    if not request.user.is_admin():
        return redirect("tasks_web:admin_login")
    tasks = Task.objects.filter(assigned_to__manager=request.user).order_by("-created_at")
    return render(request, "dashboard_admin.html", {"tasks": tasks})

@login_required
def users_list(request):
    if not request.user.is_superadmin():
        return redirect("tasks_web:admin_dashboard")
    users = User.objects.all()
    return render(request, "user_list.html", {"users": users})

@login_required
def user_create(request):
    if not request.user.is_superadmin():
        return redirect("tasks_web:admin_dashboard")
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "User created successfully.")
            return redirect("tasks_web:users_list")
    else:
        form = UserForm()
    return render(request, "user_form.html", {"form": form})

@login_required
def user_update(request, pk):
    if not request.user.is_superadmin():
        return redirect("tasks_web:admin_dashboard")
    user_instance = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserForm(request.POST, instance=user_instance)
        if form.is_valid():
            form.save()
            messages.success(request, "User updated successfully.")
            return redirect("tasks_web:users_list")
    else:
        form = UserForm(instance=user_instance)
    return render(request, "user_form.html", {"form": form})

@login_required
def user_delete(request, pk):
    if not request.user.is_superadmin():
        return redirect("tasks_web:admin_dashboard")
    user_instance = get_object_or_404(User, pk=pk)
    user_instance.delete()
    messages.success(request, "User deleted successfully.")
    return redirect("tasks_web:users_list")

@login_required
def tasks_list(request):
    if not request.user.is_admin():
        return redirect("tasks_web:admin_dashboard")
    if request.user.is_superadmin():
        tasks = Task.objects.all().order_by("-created_at")
    else:
        tasks = Task.objects.filter(assigned_to__manager=request.user).order_by("-created_at")
    return render(request, "task_list.html", {"tasks": tasks})

@login_required
def task_create(request):
    if not request.user.is_admin():
        return redirect("tasks_web:admin_dashboard")
    if request.method == 'POST':
        form = TaskForm(request.user, request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            if task.status == Task.STATUS_COMPLETED:
                if not task.completion_report or task.worked_hours is None:
                    messages.error(request, "Completion report and worked hours required for completed tasks.")
                    return render(request, "task_form.html", {"form": form})
            task.save()
            messages.success(request, "Task created successfully.")
            return redirect("tasks_web:tasks_list")
    else:
        form = TaskForm(request.user)
    return render(request, "task_form.html", {"form": form})

@login_required
def task_update(request, pk):
    if not request.user.is_admin():
        return redirect("tasks_web:admin_dashboard")
    task = get_object_or_404(Task, pk=pk)
    if request.user.role == User.ROLE_ADMIN and task.assigned_to.manager != request.user:
        messages.error(request, "Permission denied.")
        return redirect("tasks_web:admin_dashboard")
    if request.method == 'POST':
        form = TaskForm(request.user, request.POST, instance=task)
        if form.is_valid():
            new_task = form.save(commit=False)
            if new_task.status == Task.STATUS_COMPLETED and task.status != Task.STATUS_COMPLETED:
                if not new_task.completion_report or new_task.worked_hours is None:
                    messages.error(request, "Completion report and worked hours required when marking as completed.")
                    return render(request, "tasks_web/admin_panel/task_form.html", {"form": form})
            new_task.save()
            messages.success(request, "Task updated successfully.")
            return redirect("tasks_web:tasks_list")
    else:
        form = TaskForm(request.user, instance=task)
    return render(request, "task_form.html", {"form": form})

@login_required
def task_delete(request, pk):
    if not request.user.is_admin():
        return redirect("tasks_web:admin_dashboard")
    task = get_object_or_404(Task, pk=pk)
    if request.user.role == User.ROLE_ADMIN and task.assigned_to.manager != request.user:
        messages.error(request, "Permission denied.")
        return redirect("tasks_web:admin_dashboard")
    task.delete()
    messages.success(request, "Task deleted successfully.")
    return redirect("tasks_web:tasks_list")

@login_required
def task_detail(request, pk):
    if not request.user.is_admin():
        return redirect("tasks_web:admin_dashboard")
    task = get_object_or_404(Task, pk=pk)
    if request.user.role == User.ROLE_ADMIN and task.assigned_to.manager != request.user:
        messages.error(request, "Permission denied.")
        return redirect("tasks_web:admin_dashboard")
    return render(request, "task_detail.html", {"task": task})