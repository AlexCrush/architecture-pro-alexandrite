FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .

ENV OTEL_SERVICE_NAME=price-calculation
ENV OTEL_EXPORTER_OTLP_ENDPOINT=http://simplest-collector:4318/v1/traces

EXPOSE 8080
CMD ["python", "app.py"]
