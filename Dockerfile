FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
COPY adapters/ ./adapters/
COPY scripts/ ./scripts/
RUN groupadd -r appuser && useradd -r -g appuser -d /app -s /sbin/nologin appuser
USER appuser
EXPOSE 8000
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]

#____________
#. ОПТИМИЗИРОВАННЫЙ Dockerfile ДЛЯ CLOUD RUN
FROM python:3.11-slim

WORKDIR /app

# Системные зависимости + очистка для минимизации образа
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    apt-get update && apt-get install -y --no-install-recommends curl tini && \
    rm -rf /var/lib/apt/lists/*

# Код
COPY src/ ./src/
COPY scripts/ ./scripts/
COPY adapters/ ./adapters/

# Безопасность: non-root пользователь
RUN groupadd -r appuser && useradd -r -g appuser -d /app -s /sbin/nologin appuser
USER appuser

EXPOSE 8000

# Tini для корректного обработки SIGTERM от Cloud Run
ENTRYPOINT ["tini", "--"]
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--loop", "uvloop", "--http", "httptools"]
