FROM python:3.12-slim

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    portaudio19-dev \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create necessary directories
RUN mkdir -p data logs models

# Expose port
EXPOSE 8741

# Environment
ENV JARVIS_ENV=production
ENV JARVIS_HOST=0.0.0.0
ENV JARVIS_PORT=8741

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8741/health').raise_for_status()"

# Run backend (UI requires display, so Docker runs backend-only)
CMD ["uvicorn", "jarvis.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8741"]
