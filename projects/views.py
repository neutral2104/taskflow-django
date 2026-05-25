from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Project, Task
from .forms import ProjectForm, TaskForm


# ─── Dashboard ───────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    projects = Project.objects.filter(owner=request.user)
    recent_tasks = Task.objects.filter(project__owner=request.user).select_related("project")[:10]
    context = {
        "projects": projects,
        "recent_tasks": recent_tasks,
        "total_tasks": Task.objects.filter(project__owner=request.user).count(),
        "done_tasks": Task.objects.filter(project__owner=request.user, status="done").count(),
        "in_progress_tasks": Task.objects.filter(project__owner=request.user, status="in_progress").count(),
    }
    return render(request, "projects/dashboard.html", context)


# ─── Project CRUD ─────────────────────────────────────────────────────────────

@login_required
def project_list(request):
    projects = Project.objects.filter(owner=request.user)
    return render(request, "projects/project_list.html", {"projects": projects})


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    tasks = project.tasks.all()
    status_filter = request.GET.get("status", "")
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    return render(request, "projects/project_detail.html", {
        "project": project,
        "tasks": tasks,
        "status_filter": status_filter,
    })


@login_required
def project_create(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            messages.success(request, f'Project "{project.name}" created!')
            return redirect("projects:project_detail", pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, "projects/project_form.html", {"form": form, "action": "Create"})


@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, f'Project "{project.name}" updated!')
            return redirect("projects:project_detail", pk=project.pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, "projects/project_form.html", {
        "form": form, "action": "Edit", "project": project
    })


@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, owner=request.user)
    if request.method == "POST":
        name = project.name
        project.delete()
        messages.success(request, f'Project "{name}" deleted.')
        return redirect("projects:project_list")
    return render(request, "projects/project_confirm_delete.html", {"object": project, "type": "project"})


# ─── Task CRUD ────────────────────────────────────────────────────────────────

@login_required
def task_list(request):
    tasks = Task.objects.filter(project__owner=request.user).select_related("project")
    q = request.GET.get("q", "")
    status = request.GET.get("status", "")
    priority = request.GET.get("priority", "")
    if q:
        tasks = tasks.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if status:
        tasks = tasks.filter(status=status)
    if priority:
        tasks = tasks.filter(priority=priority)
    return render(request, "projects/task_list.html", {
        "tasks": tasks, "q": q, "status": status, "priority": priority,
    })


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk, project__owner=request.user)
    return render(request, "projects/task_detail.html", {"task": task})


@login_required
def task_create(request, project_pk=None):
    project = None
    if project_pk:
        project = get_object_or_404(Project, pk=project_pk, owner=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, user=request.user)
        if form.is_valid():
            task = form.save()
            messages.success(request, f'Task "{task.title}" created!')
            return redirect("projects:task_detail", pk=task.pk)
    else:
        initial = {"project": project} if project else {}
        form = TaskForm(user=request.user, initial=initial)
    return render(request, "projects/task_form.html", {
        "form": form, "action": "Create", "project": project
    })


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, project__owner=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f'Task "{task.title}" updated!')
            return redirect("projects:task_detail", pk=task.pk)
    else:
        form = TaskForm(instance=task, user=request.user)
    return render(request, "projects/task_form.html", {
        "form": form, "action": "Edit", "task": task
    })


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, project__owner=request.user)
    if request.method == "POST":
        project_pk = task.project.pk
        title = task.title
        task.delete()
        messages.success(request, f'Task "{title}" deleted.')
        return redirect("projects:project_detail", pk=project_pk)
    return render(request, "projects/project_confirm_delete.html", {"object": task, "type": "task"})
