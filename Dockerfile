FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
ENV PYTHONPATH="${PYTHONPATH}:/app"

# Output logs immediately (no buffering)
ENV PYTHONUNBUFFERED=1

CMD ["python", "app.py"]