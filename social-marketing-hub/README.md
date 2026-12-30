# Social Marketing Hub

A complete starter application for managing social-media campaigns, content calendars, drafts, scheduled posts, and performance metrics.

## Stack
- Django 5.2: authentication, admin, dashboard, business logic
- FastAPI: separate JSON API service sharing Django's ORM and database
- PostgreSQL (Docker) or SQLite (local)
- Bootstrap 5 templates
- pytest-style Django tests via Django's test runner

> **Publishing note:** This project manages content and scheduling records. Actual publishing to Instagram, Facebook, LinkedIn, TikTok, or X requires each provider's approved API, app review, OAuth credentials, and platform-specific implementation. The included scheduler marks due demo posts as published in the database; it does not post to social networks.

## Features
- Login/logout and protected dashboard
- Manage social channels (platform, account name, status)
- Create and manage campaigns
- Draft, schedule, and track posts
- Filter posts by status and platform
- Record post-performance metrics
- FastAPI endpoints for channels, campaigns, posts, and metrics
- Django admin
- Docker Compose for PostgreSQL + both application services

## Quick start (SQLite)
Requires Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000 and sign in. Admin: http://127.0.0.1:8000/admin/

In another terminal, activate the same virtual environment and run:

```bash
uvicorn fastapi_service.main:app --reload --port 8001
```

FastAPI docs: http://127.0.0.1:8001/docs

## Docker
```bash
docker compose up --build
```
Then migrate and create an admin user:
```bash
docker compose exec django python manage.py migrate
docker compose exec django python manage.py createsuperuser
```
Django: http://localhost:8000  
FastAPI: http://localhost:8001/docs

## FastAPI authentication
Set `API_KEY` in `.env`. Send it as the `X-API-Key` header to protected API routes. Example:

```bash
curl -H "X-API-Key: change-this-api-key" http://127.0.0.1:8001/api/posts
```

The `/health` endpoint is public. Never commit real secrets.

## Scheduler demo
Run once to mark due scheduled posts as published:
```bash
python manage.py publish_due_posts
```
For recurring execution, configure cron or a task scheduler. This demo command does not call external social APIs.

## GitHub
Create an empty repository named `social-marketing-hub`, then:

```bash
git init
git add .
git commit -m "Initial social marketing hub"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/social-marketing-hub.git
git push -u origin main
```

## Suggested next production steps
1. Add OAuth integrations for each social platform using official APIs.
2. Move scheduling to Celery + Redis and add retry/idempotency handling.
3. Add object storage for media uploads and virus/file validation.
4. Add per-user/team permissions, audit logs, rate limits, and monitoring.
5. Configure HTTPS, secure production secrets, backups, and deployment.

## Project layout
```text
social-marketing-hub/
├── config/                 # Django settings and URLs
├── marketing/              # Models, views, forms, admin, scheduler
├── templates/              # Bootstrap UI
├── fastapi_service/        # FastAPI app and schemas
├── tests/                  # Django tests
├── manage.py
├── requirements.txt
└── docker-compose.yml
```
