from django.contrib import admin
from .models import Project, Task


class TaskInline(admin.TabularInline):
    model = Task
    extra = 1
    fields = ("title", "status", "priority", "due_date")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "task_count", "created_at")
    list_filter = ("owner", "created_at")
    search_fields = ("name", "description")
    inlines = [TaskInline]
    readonly_fields = ("created_at", "updated_at")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "project", "status", "priority", "due_date", "created_at")
    list_filter = ("status", "priority", "project")
    search_fields = ("title", "description")
    list_editable = ("status", "priority")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"
