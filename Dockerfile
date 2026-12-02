FROM python:3.11-alpine

RUN apk update && apk add --no-cache \
                        gcc \
                        libc-dev \
                        libffi-dev \
                        linux-headers \
                        musl-dev \
                        mysql-dev \
                        postgresql-dev \
                        vim

WORKDIR /myprod

COPY myprod /myprod

RUN pip install --no-cache-dir -r requirements.txt daphne

CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "produtividade.asgi:application"]
