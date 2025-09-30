FROM python:3.12.11

WORKDIR /app

# Instalar dependências do sistema necessárias para psycopg2, pandas e certificados SSL
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    gcc \
    g++ \
    libc6-dev \
    python3-dev \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Atualizar certificados SSL
RUN update-ca-certificates

# Copiar requirements.txt
COPY requirements.txt .

# Instalar dependências com pip
RUN pip install --trusted-host files.pythonhosted.org --trusted-host pypi.org --trusted-host pypi.python.org --no-cache-dir -r requirements.txt

# Copiar o código
COPY src/ ./src/

# Configure environment variables
ENV PYTHONPATH=/app/src \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    # Remove sensitive configuration - use environment variables at runtime
    DATABASE_HOST=localhost \
    DATABASE_PORT=5432

# Clean up caches and temporary files
RUN rm -rf /root/.cache && \
    find /usr/local -type d -name __pycache__ -exec rm -r {} +

# Healthcheck
HEALTHCHECK --interval=30s --timeout=3s \
  CMD python -c "import requests; requests.get('http://localhost:8080/health')"

# Run the application
CMD ["python", "src/main.py"]