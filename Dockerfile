FROM python:3.11-slim

# system deps needed to compile face-recognition
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    libopenblas-dev \
    liblapack-dev \
    libx11-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir \
    requests \
    pymongo \
    fastapi \
    'uvicorn[standard]' \
    pillow \
    mysql-connector-python \
    python-dotenv \
    numpy \
    face-recognition \
    jinja2 \
    websockets

RUN chmod -R 755 /app

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]