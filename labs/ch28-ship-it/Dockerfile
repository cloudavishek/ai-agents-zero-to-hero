# Chapter 28: Yantra's API in a container.
# Build from the REPO ROOT (the context needs several labs):
#   docker build -f labs/ch28-ship-it/Dockerfile -t yantra-api:0.1.0 .
# The root .dockerignore lets in ONLY the files listed there: never .env, never .state/.

FROM python:3.12-slim

# Don't write .pyc files; show logs straight away
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 LABS_DIR=/app/labs

WORKDIR /app/labs/ch28-ship-it
COPY labs/ch28-ship-it/requirements-app.txt .
RUN pip install --no-cache-dir -r requirements-app.txt

# The agent (Ch20), the guards (Ch26), dbt descriptions and a read-only lakehouse snapshot (Ch16)
COPY labs/ch20-text-to-sql /app/labs/ch20-text-to-sql
COPY labs/ch26-security /app/labs/ch26-security
COPY labs/ch16-dbt-lakehouse/chai_chips/models /app/labs/ch16-dbt-lakehouse/chai_chips/models
COPY labs/ch16-dbt-lakehouse/lakehouse.duckdb /app/labs/ch16-dbt-lakehouse/lakehouse.duckdb
COPY labs/ch28-ship-it/app ./app

# Never run as root inside the container
RUN useradd --uid 10001 --no-create-home yantra
USER 10001

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
