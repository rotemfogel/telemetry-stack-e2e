FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /usr/local/bin/uv
WORKDIR /app

COPY pyproject.toml uv.lock README.md ./
COPY src/ ./src/
# Set to "--extra sdk" to bundle the SDK and OTLP exporter (Compose); on k8s the operator injects them.
ARG UV_SYNC_EXTRA=""
RUN uv sync --locked --no-dev --no-editable $UV_SYNC_EXTRA

ENV PATH="/app/.venv/bin:$PATH"
USER 10001:10001
ENTRYPOINT ["telemetry-stack-e2e"]
