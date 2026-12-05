FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Keep runtime dependencies for the API image minimal.
COPY backend/requirements-runtime.txt /tmp/requirements-runtime.txt
RUN pip install --require-hashes --only-binary=:all: -r /tmp/requirements-runtime.txt \
    && pip check \
    && rm /tmp/requirements-runtime.txt

COPY backend ./backend

EXPOSE 8000

CMD ["python", "-m", "backend.app.main"]
