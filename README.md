# TaskFlow – Django Task Manager

A full-featured task management web application built with Django, PostgreSQL, Docker, and Bootstrap 5.

---

## Features

- **User Authentication** – Register, login, logout with session management
- **Projects** – Create, view, edit, and delete projects
- **Tasks (Full CRUD)** – Create, view, edit, and delete tasks with priorities, statuses, and due dates
- **Dashboard** – Overview of all projects and recent tasks with stats
- **Search & Filter** – Filter tasks by status, priority, and keyword
- **Admin Panel** – Django admin configured for both models
- **Responsive UI** – Bootstrap 5 with a clean sidebar layout

---

## Tech Stack

| Layer      | Technology                    |
|------------|-------------------------------|
| Backend    | Django 5.0, Python 3.12       |
| Database   | PostgreSQL 16                 |
| Frontend   | Bootstrap 5.3, Bootstrap Icons|
| Server     | Gunicorn + WhiteNoise         |
| Container  | Docker + Docker Compose       |
| CI/CD      | GitHub Actions                |
| Deployment | Render / Railway              |

---

## Project Structure

```
taskmanager/
├── taskmanager/          # Django project settings & root URLs
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/             # User auth app (register/login/logout)
│   ├── views.py
│   ├── forms.py
│   └── urls.py
├── projects/             # Core app: Projects & Tasks
│   ├── models.py         # Project + Task models (ForeignKey)
│   ├── views.py          # Full CRUD views
│   ├── forms.py
│   ├── admin.py          # Django admin config
│   └── urls.py
├── templates/            # HTML templates
│   ├── base.html         # Base layout with sidebar
│   ├── accounts/
│   │   ├── login.html
│   │   └── register.html
│   └── projects/
│       ├── dashboard.html
│       ├── project_list/detail/form/confirm_delete.html
│       └── task_list/detail/form.html
├── tests/
│   ├── factories.py      # factory_boy test factories
│   └── test_taskmanager.py  # 20+ tests
├── .github/workflows/
│   └── ci.yml            # GitHub Actions CI/CD
├── Dockerfile
├── docker-compose.yml
├── render.yaml           # Render deployment config
├── requirements.txt
├── pytest.ini
├── .env.example
└── .gitignore
```

---

## Data Models

```
User (Django built-in)
  └── Project (owner FK)
        └── Task (project FK)
```

**Project**: name, description, owner (FK→User), created_at, updated_at  
**Task**: title, description, priority (low/medium/high), status (todo/in_progress/done), due_date, project (FK→Project)

---

## Local Development Setup

### 1. Clone & configure environment

```bash
git clone https://github.com/your-username/taskmanager.git
cd taskmanager

cp .env.example .env
# Edit .env with your local values
```

### 2. Option A – Run with Docker (recommended)

```bash
# Build and start all services (Django + PostgreSQL)
docker-compose up --build

# In another terminal, create a superuser
docker-compose exec web python manage.py createsuperuser
```

App runs at: http://localhost:8000  
Admin panel: http://localhost:8000/admin

### 2. Option B – Run locally (requires PostgreSQL installed)

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Update .env with your local PostgreSQL credentials, then:
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

## Running Tests

```bash
# Option A – Docker
docker-compose exec web pytest tests/ -v

# Option B – Local (ensure DB is running and .env is set)
pytest tests/ -v

# Run a specific test class
pytest tests/test_taskmanager.py::TestTaskModel -v
```

The test suite covers:
- Model behavior (str, relationships, cascades, properties)
- Authentication (register, login, logout, redirect)
- Project CRUD (list, create, edit, delete, authorization)
- Task CRUD (create, edit, delete, search, filter)
- Dashboard stats

---

## Deployment

### Deploy to Render (recommended free tier)

1. Push your code to GitHub
2. Go to [render.com](https://render.com) → New → Blueprint
3. Connect your GitHub repo – Render will detect `render.yaml` automatically
4. It will create both a **PostgreSQL database** and a **web service**
5. Set `SECRET_KEY` to a strong random value in the Render dashboard

> The `render.yaml` in this repo configures everything automatically.

### Deploy to Railway

```bash
# Install Railway CLI
npm i -g @railway/cli

# Login and deploy
railway login
railway init
railway add --plugin postgresql
railway up
```

Set these environment variables in Railway dashboard:
- `SECRET_KEY` (generate with: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`)
- `DEBUG=False`
- `ALLOWED_HOSTS=your-app.up.railway.app`
- DB variables are auto-injected by Railway's PostgreSQL plugin

---

## CI/CD (GitHub Actions)

The workflow in `.github/workflows/ci.yml` runs on every push:

1. **Test job** – Spins up PostgreSQL, installs deps, runs `pytest`, checks for missing migrations
2. **Docker job** (main branch only) – Builds and pushes the Docker image to GitHub Container Registry

To enable the Docker push, ensure your repository has `GITHUB_TOKEN` (automatic) and the workflow has `packages: write` permission.

---

## Environment Variables Reference

| Variable       | Description                          | Default       |
|----------------|--------------------------------------|---------------|
| `SECRET_KEY`   | Django secret key                    | *(required)*  |
| `DEBUG`        | Debug mode (True/False)              | `True`        |
| `ALLOWED_HOSTS`| Space-separated allowed hosts        | `localhost`   |
| `DB_NAME`      | PostgreSQL database name             | `taskmanager` |
| `DB_USER`      | PostgreSQL username                  | `postgres`    |
| `DB_PASSWORD`  | PostgreSQL password                  | `postgres`    |
| `DB_HOST`      | PostgreSQL host                      | `localhost`   |
| `DB_PORT`      | PostgreSQL port                      | `5432`        |

---

## Admin Panel

Access at `/admin/` with superuser credentials.

- **ProjectAdmin** – Inline task editing, search by name, filter by owner
- **TaskAdmin** – Inline status/priority editing, date hierarchy, search & filter

---

## License

MIT
