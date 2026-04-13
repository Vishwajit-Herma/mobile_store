FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 🔥 Remove build deps (reduce size)
RUN apt-get purge -y gcc && apt-get autoremove -y

# Copy FULL project
COPY . /app

# CRITICAL: Create volume mount points and assign ownership BEFORE switching users
RUN mkdir -p /app/static /app/media && \
    adduser --disabled-password appuser && \
    chown -R appuser:appuser /app

USER appuser

# Expose port (Documentation purposes)
EXPOSE 8000

# Provide a default command just in case compose is not used
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
