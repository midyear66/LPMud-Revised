FROM python:3.12-slim-bookworm

# Prevent Python from writing .pyc files and enable unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install system dependencies for Pillow
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libjpeg62-turbo-dev \
        zlib1g-dev \
        libfreetype6-dev && \
    rm -rf /var/lib/apt/lists/*

# Create non-root user (uid 1000 matches host user and mud container)
RUN groupadd -g 1000 admin && \
    useradd -u 1000 -g admin -m -s /bin/sh admin

WORKDIR /app

# Install Python dependencies
COPY admin/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY admin/*.py ./
COPY admin/templates/ ./templates/
COPY admin/static/ ./static/

# Create writable directories
RUN mkdir -p /backups /admin-data && \
    chown -R admin:admin /app /backups /admin-data

USER admin

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/login')" || exit 1

# Threads: each open web client holds one, see MAX_CLIENTS in webclient.py.
# Keep one worker: the scheduler and login limits live in its memory.
# Check the settings first: gunicorn would restart a failing worker forever
CMD ["sh", "-c", "python -c 'from config import Config; Config.validate()' && exec gunicorn --bind 0.0.0.0:8080 --workers 1 --threads 32 --timeout 0 'app:create_app()'"]
