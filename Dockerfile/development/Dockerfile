FROM docker.arvancloud.ir/python:3.13

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

COPY requirements/ requirements/

RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements/development.txt

COPY . /app

LABEL version="1.0"

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]

CMD ["daphne", "config.asgi:application", "--bind", "0.0.0.0", "--port", "8000"]