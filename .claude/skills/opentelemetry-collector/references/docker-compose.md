# Running the Collector in Docker and Docker Compose

Target `linux/amd64` and `linux/arm64`, and pin every image by digest.

## Image

- `otel/opentelemetry-collector-contrib` holds every contrib component. `otel/opentelemetry-collector` is the small
  core distribution.
- Read the digest of the multi-platform index, and check both platforms are in it, with
  `docker buildx imagetools inspect otel/opentelemetry-collector-contrib:<version>`.
- The image has no shell and no `curl`. `docker exec ... sh` and a Compose `healthcheck` that runs a command inside
  the container cannot work. Probe from the host or from another container.
- The process runs as UID and GID 10001. The binary is the entrypoint.

## Compose service

```yaml
services:
  otel-queue-init:
    image: busybox@sha256:<digest>
    command: ["chown", "10001:10001", "/var/lib/otelcol"]
    volumes:
      - otel-queue:/var/lib/otelcol

  otel-collector:
    image: otel/opentelemetry-collector-contrib@sha256:<digest>
    command: ["--config=/etc/otelcol/config.yaml"]
    depends_on:
      otel-queue-init:
        condition: service_completed_successfully
    read_only: true
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    mem_limit: 512m
    environment:
      GOMEMLIMIT: 320MiB
      BACKEND_ENDPOINT: ${BACKEND_ENDPOINT:?set in .env}
      BACKEND_TOKEN: ${BACKEND_TOKEN:?set in .env}
    volumes:
      - ./collector.yaml:/etc/otelcol/config.yaml:ro
      - otel-queue:/var/lib/otelcol
    ports:
      - "127.0.0.1:4317:4317"
      - "127.0.0.1:4318:4318"
      - "127.0.0.1:13133:13133"
    restart: unless-stopped

volumes:
  otel-queue:
```

- **Listener addresses.** A listener on the container's `127.0.0.1` is unreachable through a published port or from
  another container. In the Collector configuration, bind the OTLP receiver and `health_check` to the service name:
  `otel-collector:4317`, `otel-collector:4318`, `otel-collector:13133`. Do not use `0.0.0.0`.
- **Published ports.** Publish on the host's loopback, as shown. Publish on another interface only for clients on
  other hosts, and then add TLS and authentication. Services in the same Compose project need no published port;
  they set `OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4317`. Port 4317 is gRPC and 4318 is HTTP.
- **Queue volume.** A new named volume is owned by root, and the Collector fails at startup with a permission error
  on its storage directory. The one-shot `otel-queue-init` service fixes ownership first.
- **Secrets.** Compose reads the two variables from an untracked `.env` file or the shell, and `${VAR:?message}`
  stops `docker compose up` when one is missing. The Collector does not read `OTEL_EXPORTER_OTLP_*` variables for
  its pipelines; those configure SDKs.
- **Memory.** Set `mem_limit`, let `memory_limiter` use `limit_percentage`, and set `GOMEMLIMIT` to about 80% of the
  limiter's hard limit.
- Do not set `container_name` or a top-level `version` key.

Check a change before starting it:

```bash
docker compose config --quiet
docker compose run --rm --no-deps otel-collector validate --config=/etc/otelcol/config.yaml
docker compose up -d
curl --fail http://127.0.0.1:13133/
docker compose logs otel-collector
```

A 200 from the health endpoint means the process is ready, not that data reaches the backend.

## Host and container telemetry

- `host_metrics` reads the host through a read-only bind mount: mount `/:/hostfs:ro` and set `root_path: /hostfs`. It
  needs no privileged mode. Never run the Collector privileged.
- `file_log` reading container logs needs `storage: <file_storage id>`, so read offsets survive a restart.
- `docker_stats` needs the Docker socket, and access to that socket is equivalent to root on the host. Mount it only
  on a Collector that receives nothing from the network.

## More than one replica

- `deploy.replicas` gives several Collectors behind one service name, which Docker's DNS resolves to every replica.
  Published host ports collide across replicas; publish from a single front tier.
- Replicas of one service share its named volume and must not share a queue directory. Keep the replicated tier
  stateless and put the persistent queue on the tier in front of it, or use separate services with separate volumes.
