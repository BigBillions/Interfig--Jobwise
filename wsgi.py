"""Production entry point: gunicorn wsgi:app -w 1 --threads 4 (one worker so the scheduler runs once)."""
from app import app, start_scheduler
start_scheduler()
