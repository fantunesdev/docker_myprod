"""Compatibilidade com o my_conf da main, usando somente dados de desenvolvimento."""

import os

SECRET_DJANGO = os.environ["SECRET_KEY"]
HOSTS = ["localhost", "127.0.0.1", "app-myprod", "testserver"]
BANCO_DE_DADOS = os.environ["MYSQL_DATABASE"]
USUARIO = os.environ["MYSQL_USER"]
SENHA = os.environ["MYSQL_PASSWORD"]
SERVIDOR = os.environ["MYSQL_HOST"]
PORTA = os.environ["MYSQL_PORT"]
