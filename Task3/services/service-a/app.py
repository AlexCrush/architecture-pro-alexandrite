import os

import requests
from flask import Flask, jsonify
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

SERVICE_NAME = os.getenv("OTEL_SERVICE_NAME", "orders")
PRICE_URL = os.getenv("PRICE_SERVICE_URL", "http://service-b:8080/")
OTLP_ENDPOINT = os.getenv(
    "OTEL_EXPORTER_OTLP_ENDPOINT",
    "http://simplest-collector:4318/v1/traces",
)

resource = Resource.create({"service.name": SERVICE_NAME})
provider = TracerProvider(resource=resource)
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=OTLP_ENDPOINT)))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer(__name__)

app = Flask(__name__)
FlaskInstrumentor().instrument_app(app)
RequestsInstrumentor().instrument()


@app.get("/")
def create_order():
    with tracer.start_as_current_span("accept-order") as span:
        span.set_attribute("order.step", "SUBMITTED")
        span.set_attribute("mesh.role", "orders")
        response = requests.get(PRICE_URL, timeout=5)
        response.raise_for_status()
        return jsonify(
            {
                "service": SERVICE_NAME,
                "status": "ok",
                "price_service": response.json(),
            }
        )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
