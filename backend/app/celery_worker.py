from .tasks import celery

# Run with: celery -A app.celery_worker.celery worker --loglevel=info

if __name__ == '__main__':
    celery.start()
