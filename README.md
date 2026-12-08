# Telemetry stack demo

The Python app exports `demo_uptime_seconds` as an OpenTelemetry gauge once per second over OTLP/HTTP.

```text
Python emitter → OpenTelemetry Collector → Kafka → Vector → VictoriaMetrics
```

The Collector writes OTLP protobuf to the `otlp_metrics` topic on a single Kafka broker in KRaft mode. Vector posts each Kafka value as one protobuf request to VictoriaMetrics. Kafka and the bundled VictoriaMetrics instance use pod-local storage, which is discarded when their pods are replaced.

## Run locally on kind

From the repository root, with Docker, kind, Helm, and kubectl installed:

```sh
kind create cluster --name telemetry-demo
docker build -t telemetry-stack-e2e:0.1.0 .
kind load docker-image telemetry-stack-e2e:0.1.0 --name telemetry-demo

helm upgrade --install telemetry ./charts/telemetry-stack \
  --kube-context kind-telemetry-demo \
  --namespace telemetry --create-namespace --wait --timeout 5m

helm test telemetry --kube-context kind-telemetry-demo \
  --namespace telemetry --logs --timeout 2m
```

The Helm test waits for VictoriaMetrics to return at least three distinct samples recorded after the test started.

To inspect the samples, leave the port-forward running in a separate terminal.

```sh
kubectl --context kind-telemetry-demo -n telemetry \
  port-forward svc/telemetry-victoriametrics 8428:8428

curl -fsSG http://127.0.0.1:8428/api/v1/export \
  --data-urlencode 'match[]=demo_uptime_seconds' \
  --data-urlencode 'start=-30s'
```

On a remote cluster, publish the app image to a registry reachable by the nodes and set `app.image` to the published image reference.

## Use an external address

- Set `app.otlpMetricsEndpoint` to a full OTLP/HTTP metrics URL, such as `https://collector.example.com/v1/metrics`. This redirects the packaged app to that receiver. Use `app.extraEnv` to configure additional OpenTelemetry environment variables, including headers sourced from a Kubernetes Secret.
- To send from outside the cluster into this chart, keep the deployed app's default endpoint and expose the Collector. For local access, run `kubectl --context kind-telemetry-demo -n telemetry port-forward svc/telemetry-collector 4318:4318`. On a cluster with a load balancer controller, set `collector.serviceType=LoadBalancer` for direct OTLP/HTTP access on port 4318. The bundled receiver uses plaintext HTTP.
- To send to an existing VictoriaMetrics instance, set `victoriaMetrics.enabled=false` and `vector.victoriaMetricsEndpoint` to its full OTLP ingestion URL, such as `http://victoriametrics.example.com:8428/opentelemetry/v1/metrics`. The Helm smoke test is available with the bundled endpoints.

Run the emitter directly with Python 3.13 and uv. Use the Collector port-forward to test the deployed pipeline from outside the cluster, or substitute your own OTLP/HTTP metrics URL.

```sh
OTEL_EXPORTER_OTLP_METRICS_ENDPOINT=http://127.0.0.1:4318/v1/metrics \
  uv run --locked telemetry-stack-e2e
```

## Remove the demo

```sh
kind delete cluster --name telemetry-demo
```
