FROM mcr.microsoft.com/playwright/python:v1.44.0-jammy

WORKDIR /app

# Install system dependencies for ReportLab
RUN apt-get update && apt-get install -y \
    fonts-liberation \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install playwright browsers
RUN playwright install chromium

COPY . .

# Run FastAPI by default
CMD ["uvicorn", "riteofway.api.routes:router", "--host", "0.0.0.0", "--port", "8000"]
