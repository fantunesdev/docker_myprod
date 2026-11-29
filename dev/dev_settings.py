"""Configuração exclusiva de desenvolvimento, baseada no ambiente do Compose."""

import os

from produtividade.settings import *  # noqa: E402,F403

DEBUG = True
STATICFILES_DIRS = [os.path.join(BASE_DIR, "atividades", "static")]  # noqa: F405
MEDIA_ROOT = os.path.join(BASE_DIR, "media")  # noqa: F405
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
