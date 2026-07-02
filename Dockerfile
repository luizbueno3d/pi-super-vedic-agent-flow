FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for pyswisseph
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY backend/ ./backend/
COPY backend/data/schema.sql ./backend/data/schema.sql

# Expose port
EXPOSE 8000

# Run the server
CMD ["python", "-m", "uvicorn", "backend.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
