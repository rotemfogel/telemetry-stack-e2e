import logging
import signal
from threading import Event
from time import monotonic

from opentelemetry import metrics
from opentelemetry._logs import SeverityNumber, get_logger
from opentelemetry.metrics import CallbackOptions, Observation

NAME = "telemetry-stack-e2e"


def main() -> None:
    """Emit a gauge and a log every second through the OpenTelemetry API.

    The SDK and OTLP exporters are not configured here: on Kubernetes the
    OpenTelemetry Operator injects them, elsewhere run under
    `opentelemetry-instrument` (see the `sdk` extra).
    """
    logging.basicConfig(level=logging.INFO)
    stop = Event()

    def request_shutdown(_signum, _frame) -> None:
        stop.set()

    signal.signal(signal.SIGINT, request_shutdown)
    signal.signal(signal.SIGTERM, request_shutdown)

    started = monotonic()

    def observe_uptime(_options: CallbackOptions) -> list[Observation]:
        return [Observation(monotonic() - started)]

    metrics.get_meter(NAME).create_observable_gauge(
        "demo_uptime_seconds",
        callbacks=[observe_uptime],
        unit="s",
        description="Time since the demo emitter started",
    )
    otel_logger = get_logger(NAME)
    logging.info("Emitting demo_uptime_seconds and a log every second")
    while not stop.wait(1):
        otel_logger.emit(
            severity_number=SeverityNumber.INFO,
            severity_text="INFO",
            body="demo heartbeat",
            attributes={"uptime_seconds": monotonic() - started},
        )
