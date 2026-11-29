FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    TRAFFIC_DATA_DIR=/app/runtime \
    TRAFFIC_MODELS_DIR=/app/models \
    TRAFFIC_CONFIG_PATH=/app/configs/camera.example.json \
    TRAFFIC_DEVICE=cpu

WORKDIR /app

# OpenCV + FFmpeg system libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg libglib2.0-0 libgl1 && \
    rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md ./
COPY traffic_violation ./traffic_violation
COPY configs ./configs

# Install CPU PyTorch + app & inference deps (for GPU VPS, swap PyTorch index-url to CUDA and set TRAFFIC_DEVICE=0)
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -e ".[inference]"

RUN mkdir -p /app/runtime /app/models

# Localhost usage: publish ONLY to loopback, e.g. `docker run --rm -p 127.0.0.1:8000:8000 ...`.
# Never publish directly with `-p 8000:8000` without adding authentication first.
EXPOSE 8000

CMD ["sh", "-c", "uvicorn traffic_violation.app:app --host ${TRAFFIC_HOST:-0.0.0.0} --port ${PORT:-8000}"]
