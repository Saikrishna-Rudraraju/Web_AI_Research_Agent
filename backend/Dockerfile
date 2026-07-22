# syntax=docker/dockerfile:1
FROM python:3.12-slim-bookworm

WORKDIR /app

# System deps for Playwright/Chromium
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Chromium + its OS-level dependencies for Playwright.
# This step makes the image large (~1.5-2GB) - that's expected for a
# browser-automation service.
RUN playwright install --with-deps chromium

COPY . .

RUN mkdir -p /app/screenshots

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
