FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Python configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install dependencies first for Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application and migration files
COPY src/ ./src/
COPY migrations/ ./migrations/
COPY alembic.ini .

# Expose FastAPI port
EXPOSE 8000

# Start FastAPI
CMD ["uvicorn", "src:app", "--host", "0.0.0.0", "--port", "8000"]