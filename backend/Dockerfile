# Backend Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Instalar Poetry
RUN pip install poetry

# Copiar arquivos de dependência
COPY pyproject.toml poetry.lock* ./

# Instalar dependências
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root

# Copiar código fonte
COPY . .

# Expor porta
EXPOSE 9000

# Comando para rodar
CMD ["python", "api.py"]
