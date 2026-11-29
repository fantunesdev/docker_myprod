"""Configuração exclusiva do ambiente local, sem carregar o my_conf do checkout."""

import os
import sys

import dev_conf

# O settings da main importa my_conf antes de definir DATABASES e SECRET_KEY.
sys.modules["my_conf"] = dev_conf
from produtividade.settings import *  # noqa: E402,F403

DEBUG = True
ALLOWED_HOSTS = dev_conf.HOSTS
STATICFILES_DIRS = [os.path.join(BASE_DIR, "atividades", "static")]  # noqa: F405
MEDIA_ROOT = os.path.join(BASE_DIR, "media")  # noqa: F405
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
