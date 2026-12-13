FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend backend
COPY database database
COPY ml ml
COPY correlation correlation
COPY ai ai
COPY response response
COPY scripts scripts
COPY data data
COPY models models
RUN python -m scripts.train_models
EXPOSE 8000
CMD ["sh","-c","uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

