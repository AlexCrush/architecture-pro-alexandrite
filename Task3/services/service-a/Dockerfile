FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .

ENV OTEL_SERVICE_NAME=orders
ENV PRICE_SERVICE_URL=http://service-b:8080/
ENV OTEL_EXPORTER_OTLP_ENDPOINT=http://simplest-collector:4318/v1/traces

EXPOSE 8080
CMD ["python", "app.py"]
