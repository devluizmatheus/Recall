FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POETRY_VIRTUALENVS_CREATE=false

WORKDIR /app

RUN pip install --no-cache-dir poetry

# Primeiro só as dependências: se o código mudar e elas não,
# o Docker reaproveita esta etapa e o build fica rápido
COPY pyproject.toml poetry.lock ./
RUN poetry install --only main --no-root --no-interaction --no-ansi

COPY . .

EXPOSE 8000

# Aplica as migrações e sobe a API
CMD ["sh", "-c", "alembic upgrade head && fastapi run recall/app.py --host 0.0.0.0 --port 8000"]