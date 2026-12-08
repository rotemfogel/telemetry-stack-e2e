import logging
import signal
from threading import Event
from time import monotonic

from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.metrics import CallbackOptions, Observation
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    stop = Event()

    def request_shutdown(_signum, _frame) -> None:
        stop.set()

    signal.signal(signal.SIGINT, request_shutdown)
    signal.signal(signal.SIGTERM, request_shutdown)

    started = monotonic()

    def observe_uptime(_options: CallbackOptions) -> list[Observation]:
        return [Observation(monotonic() - started)]

    provider = MeterProvider(
        resource=Resource.create({"service.name": "telemetry-stack-e2e"}),
        metric_readers=[
            PeriodicExportingMetricReader(
                OTLPMetricExporter(),
                export_interval_millis=1000,
            )
        ],
        shutdown_on_exit=False,
    )
    try:
        meter = provider.get_meter("telemetry-stack-e2e")
        meter.create_observable_gauge(
            "demo_uptime_seconds",
            callbacks=[observe_uptime],
            unit="s",
            description="Time since the demo emitter started",
        )
        logging.info("Exporting demo_uptime_seconds via OTLP/HTTP every second")
        stop.wait()
    finally:
        provider.shutdown()
