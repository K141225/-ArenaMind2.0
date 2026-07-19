FROM python:3.12-slim

# System dependencies needed by OpenCV / reportlab / gTTS network calls
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p data reports data/logs

ENV PYTHONUNBUFFERED=1
EXPOSE 8501 8000

# Default command runs the Streamlit UI. The FastAPI backend can be run
# separately (see docker-compose.yml) or by overriding this command with:
#   uvicorn api.main:app --host 0.0.0.0 --port 8000
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
