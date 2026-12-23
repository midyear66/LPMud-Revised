"""Environment-based configuration for the admin dashboard."""

import os
import sys
import time


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "")

    # Cache-busting version — changes on every app start
    APP_VERSION = str(int(time.time()))
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")

    # Paths inside the Docker container
    MUDLIB_PATH = os.environ.get("MUDLIB_PATH", "/mud/lib")
    SAVE_PATH = os.environ.get("SAVE_PATH", "/mud/lib/players")
    LOG_PATH = os.environ.get("LOG_PATH", "/mud/lib/log")
    DOCS_PATH = os.environ.get("DOCS_PATH", "/docs")
    SCRIPTS_PATH = os.environ.get("SCRIPTS_PATH", "/scripts")
    BACKUP_PATH = os.environ.get("BACKUP_PATH", "/backups")
    ADMIN_DATA_PATH = os.environ.get("ADMIN_DATA_PATH", "/admin-data")

    # Upload limit (500 MB)
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024

    # Docker container name for the game server
    LPMUD_CONTAINER_NAME = os.environ.get("LPMUD_CONTAINER_NAME", "lpmud-server")

    # Session
    SESSION_TIMEOUT_MINUTES = int(os.environ.get("SESSION_TIMEOUT_MINUTES", "480"))
    PERMANENT_SESSION_LIFETIME = SESSION_TIMEOUT_MINUTES * 60

    # Rate limiting
    LOGIN_MAX_ATTEMPTS = 5
    LOGIN_LOCKOUT_SECONDS = 60

    # Session cookie security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    @classmethod
    def validate(cls):
        """Refuse to start if required env vars are missing."""
        if not cls.SECRET_KEY:
            print("FATAL: SECRET_KEY env var must be set.", file=sys.stderr)
            sys.exit(1)
        # The placeholder in .env.example is public: anyone could forge a login.
        if cls.SECRET_KEY.startswith("generate-with") or len(cls.SECRET_KEY) < 32:
            print(
                "FATAL: SECRET_KEY is the example placeholder or too short. "
                'Generate one: python3 -c "import secrets; print(secrets.token_hex(32))"',
                file=sys.stderr,
            )
            sys.exit(1)
        if not cls.ADMIN_PASSWORD:
            print("FATAL: ADMIN_PASSWORD env var must be set.", file=sys.stderr)
            sys.exit(1)
        if cls.ADMIN_PASSWORD == "changeme":
            print("FATAL: ADMIN_PASSWORD is the example placeholder.", file=sys.stderr)
            sys.exit(1)
