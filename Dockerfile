# TASKSMITH Dockerfile

FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV TASKSMITH_ENV=production
ENV FLASK_ENV=production

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd --create-home --shell /bin/bash tasksmith

# Set work directory
WORKDIR /app

# Copy requirements first for better caching
COPY pyproject.toml ./

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir -e .

# Copy source code
COPY src/ ./src/
COPY README.md ./

# Create data directory
RUN mkdir -p /app/data && chown -R tasksmith:tasksmith /app

# Switch to non-root user
USER tasksmith

# Expose port for web interface
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "from src.engine import TasksmithEngine; TasksmithEngine('health_check', '/tmp')" || exit 1

# Default command runs the web interface
CMD ["python", "-m", "src.web"]

# Labels for metadata
LABEL maintainer="TASKSMITH Team <dev@tasksmith.ai>"
LABEL version="0.1.0"
LABEL description="Autonomous Personal Operations System"
