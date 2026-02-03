FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create directory for SQLite database
RUN mkdir -p /app/data

# Default ports for API and Prometheus metrics
EXPOSE 8000 9090

CMD ["python", "-m", "arena_agent"]
