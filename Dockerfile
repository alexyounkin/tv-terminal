# MARKET TERMINAL: the page (examples/) and the backend in one small image.
# Build with yfinance:  docker build --build-arg WITH_YFINANCE=true -t tv-terminal .
FROM python:3.12-slim

ARG WITH_YFINANCE=false
RUN useradd --create-home app
WORKDIR /app

COPY backend/requirements*.txt backend/
RUN pip install --no-cache-dir -r backend/requirements.txt \
 && if [ "$WITH_YFINANCE" = "true" ]; then pip install --no-cache-dir -r backend/requirements-yfinance.txt; fi

COPY backend/terminal_backend backend/terminal_backend
COPY examples examples

USER app
WORKDIR /app/backend
ENV PORT=8080 PYTHONUNBUFFERED=1
CMD exec uvicorn terminal_backend.main:app --host 0.0.0.0 --port "$PORT" --proxy-headers --forwarded-allow-ips "*"
