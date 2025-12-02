FROM python:3.11-slim

WORKDIR /app

# Install system dependencies if needed (e.g. for html2canvas proxy or video gen)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Ensure database file exists or is created
# (Application logic handles db creation, but volume mapping persists it)

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
