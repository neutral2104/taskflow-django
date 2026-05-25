import pytest
from django.urls import reverse
from django.contrib.auth.models import User
from projects.models import Project, Task
from .factories import UserFactory, ProjectFactory, TaskFactory


# ─── Model Tests ──────────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestProjectModel:
    def test_project_str(self):
        project = ProjectFactory(name="My Project")
        assert str(project) == "My Project"

    def test_project_owner_relationship(self):
        user = UserFactory()
        project = ProjectFactory(owner=user)
        assert project.owner == user
        assert project in user.projects.all()

    def test_task_count_property(self):
        project = ProjectFactory()
        assert project.task_count == 0
        TaskFactory(project=project)
        TaskFactory(project=project)
        assert project.task_count == 2

    def test_completed_task_count(self):
        project = ProjectFactory()
        TaskFactory(project=project, status="todo")
        TaskFactory(project=project, status="done")
        TaskFactory(project=project, status="done")
        assert project.completed_task_count == 2

    def test_deleting_project_cascades_tasks(self):
        project = ProjectFactory()
        TaskFactory(project=project)
        TaskFactory(project=project)
        pk = project.pk
        project.delete()
        assert Task.objects.filter(project_id=pk).count() == 0


@pytest.mark.django_db
class TestTaskModel:
    def test_task_str(self):
        task = TaskFactory(title="Fix login bug")
        assert str(task) == "Fix login bug"

    def test_task_default_status(self):
        task = TaskFactory()
        assert task.status == "todo"

    def test_task_default_priority(self):
        task = TaskFactory()
        assert task.priority == "medium"

    def test_task_foreign_key(self):
        project = ProjectFactory()
        task = TaskFactory(project=project)
        assert task.project == project
        assert task in project.tasks.all()

    def test_task_priority_choices(self):
        valid_priorities = ["low", "medium", "high"]
        for p in valid_priorities:
            task = TaskFactory(priority=p)
            assert task.priority == p

    def test_task_status_choices(self):
        valid_statuses = ["todo", "in_progress", "done"]
        for s in valid_statuses:
            task = TaskFactory(status=s)
            assert task.status == s


# ─── Authentication Tests ─────────────────────────────────────────────────────

@pytest.mark.django_db
class TestAuthentication:
    def test_register_new_user(self, client):
        response = client.post(reverse("accounts:register"), {
            "username": "newuser",
            "email": "new@example.com",
            "password1": "SecurePass123!",
            "password2": "SecurePass123!",
        })
        assert response.status_code == 302
        assert User.objects.filter(username="newuser").exists()

    def test_login_valid_credentials(self, client):
        user = UserFactory()
        response = client.post(reverse("accounts:login"), {
            "username": user.username,
            "password": "testpass123",
        })
        assert response.status_code == 302

    def test_login_invalid_credentials(self, client):
        response = client.post(reverse("accounts:login"), {
            "username": "nonexistent",
            "password": "wrongpass",
        })
        assert response.status_code == 200  # stays on login page

    def test_logout(self, client):
        user = UserFactory()
        client.force_login(user)
        response = client.get(reverse("accounts:logout"))
        assert response.status_code == 302

    def test_dashboard_requires_login(self, client):
        response = client.get(reverse("projects:dashboard"))
        assert response.status_code == 302
        assert "/accounts/login/" in response["Location"]


# ─── Project View Tests ───────────────────────────────────────────────────────

@pytest.mark.django_db
class TestProjectViews:
    def test_project_list_authenticated(self, client):
        user = UserFactory()
        client.force_login(user)
        ProjectFactory(owner=user)
        response = client.get(reverse("projects:project_list"))
        assert response.status_code == 200

    def test_user_only_sees_own_projects(self, client):
        user1 = UserFactory()
        user2 = UserFactory()
        p1 = ProjectFactory(owner=user1, name="User1 Project")
        p2 = ProjectFactory(owner=user2, name="User2 Project")
        client.force_login(user1)
        response = client.get(reverse("projects:project_list"))
        assert p1 in response.context["projects"]
        assert p2 not in response.context["projects"]

    def test_create_project(self, client):
        user = UserFactory()
        client.force_login(user)
        response = client.post(reverse("projects:project_create"), {
            "name": "New Project",
            "description": "A great project",
        })
        assert response.status_code == 302
        assert Project.objects.filter(name="New Project", owner=user).exists()

    def test_edit_project(self, client):
        user = UserFactory()
        project = ProjectFactory(owner=user, name="Old Name")
        client.force_login(user)
        response = client.post(reverse("projects:project_edit", args=[project.pk]), {
            "name": "New Name",
            "description": "Updated desc",
        })
        project.refresh_from_db()
        assert project.name == "New Name"

    def test_delete_project(self, client):
        user = UserFactory()
        project = ProjectFactory(owner=user)
        pk = project.pk
        client.force_login(user)
        response = client.post(reverse("projects:project_delete", args=[pk]))
        assert response.status_code == 302
        assert not Project.objects.filter(pk=pk).exists()

    def test_cannot_access_other_users_project(self, client):
        user1 = UserFactory()
        user2 = UserFactory()
        project = ProjectFactory(owner=user2)
        client.force_login(user1)
        response = client.get(reverse("projects:project_detail", args=[project.pk]))
        assert response.status_code == 404


# ─── Task View Tests ──────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestTaskViews:
    def test_create_task(self, client):
        user = UserFactory()
        project = ProjectFactory(owner=user)
        client.force_login(user)
        response = client.post(reverse("projects:task_create"), {
            "title": "New Task",
            "description": "Task description",
            "priority": "high",
            "status": "todo",
            "project": project.pk,
        })
        assert response.status_code == 302
        assert Task.objects.filter(title="New Task", project=project).exists()

    def test_edit_task(self, client):
        user = UserFactory()
        project = ProjectFactory(owner=user)
        task = TaskFactory(project=project, title="Old Title")
        client.force_login(user)
        client.post(reverse("projects:task_edit", args=[task.pk]), {
            "title": "Updated Title",
            "description": "",
            "priority": "low",
            "status": "done",
            "project": project.pk,
        })
        task.refresh_from_db()
        assert task.title == "Updated Title"
        assert task.status == "done"

    def test_delete_task(self, client):
        user = UserFactory()
        project = ProjectFactory(owner=user)
        task = TaskFactory(project=project)
        pk = task.pk
        client.force_login(user)
        response = client.post(reverse("projects:task_delete", args=[pk]))
        assert response.status_code == 302
        assert not Task.objects.filter(pk=pk).exists()

    def test_task_list_search(self, client):
        user = UserFactory()
        project = ProjectFactory(owner=user)
        task1 = TaskFactory(project=project, title="Fix login bug")
        task2 = TaskFactory(project=project, title="Add dashboard")
        client.force_login(user)
        response = client.get(reverse("projects:task_list") + "?q=login")
        tasks = response.context["tasks"]
        assert task1 in tasks
        assert task2 not in tasks

    def test_task_list_filter_by_status(self, client):
        user = UserFactory()
        project = ProjectFactory(owner=user)
        task_todo = TaskFactory(project=project, status="todo")
        task_done = TaskFactory(project=project, status="done")
        client.force_login(user)
        response = client.get(reverse("projects:task_list") + "?status=done")
        tasks = response.context["tasks"]
        assert task_done in tasks
        assert task_todo not in tasks


# ─── Dashboard Tests ──────────────────────────────────────────────────────────

@pytest.mark.django_db
class TestDashboard:
    def test_dashboard_shows_correct_stats(self, client):
        user = UserFactory()
        project = ProjectFactory(owner=user)
        TaskFactory(project=project, status="done")
        TaskFactory(project=project, status="in_progress")
        TaskFactory(project=project, status="todo")
        client.force_login(user)
        response = client.get(reverse("projects:dashboard"))
        assert response.status_code == 200
        assert response.context["total_tasks"] == 3
        assert response.context["done_tasks"] == 1
        assert response.context["in_progress_tasks"] == 1
