FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for Playwright + xvfb for non-headless mode
RUN apt-get update && apt-get install -y --no-install-recommends \
    wget \
    gnupg \
    libnss3 \
    libnspr4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxrandr2 \
    libgbm1 \
    libpango-1.0-0 \
    libcairo2 \
    libasound2 \
    libatspi2.0-0 \
    xvfb \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN playwright install chromium --with-deps

COPY . .

RUN mkdir -p /app/data /app/logs

EXPOSE 8765

# Use xvfb-run for virtual display when SCRAPER_HEADLESS=false
CMD ["sh", "-c", "if [ \"$SCRAPER_HEADLESS\" = \"false\" ]; then xvfb-run python -m uvicorn src.app:app --host 0.0.0.0 --port 8765; else python -m uvicorn src.app:app --host 0.0.0.0 --port 8765; fi"]
