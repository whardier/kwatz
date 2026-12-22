# Security: TLS, authentication, redaction, and exposure

Credentials never appear as literal values in a configuration file, a Compose file, or an example. Reference them
with `${env:NAME}` and supply them from a secret store or an untracked `.env` file.

## Listener exposure

- Component endpoints default to `localhost`. Keep that for anything only local processes need.
- When other hosts or containers must connect, bind to a specific address or name, not `0.0.0.0`. In Docker Compose,
  bind to the service name and publish the port on the host's loopback (see `docker-compose.md`).
- A listener that crosses a trust boundary needs TLS and an authenticator. Network position is not authentication.
- Keep `health_check`, `pprof`, and `zpages` on loopback and do not publish their ports beyond the host's loopback.
  Enable `pprof` and `zpages` only while diagnosing, with an explicit endpoint such as `127.0.0.1:1777`. An endpoint
  written as `":1777"` listens on every interface.

## TLS and authentication

Authentication is an extension: define it, list it under `service.extensions`, and reference it with
`auth.authenticator`. Use it with TLS; a bearer token over clear text is disclosed to the network.

```yaml
extensions:
  bearertokenauth/ingest:           # server side: checks incoming requests
    scheme: Bearer
    token: ${env:INGEST_TOKEN}
  basic_auth/backend:               # client side: adds credentials to outgoing requests
    client_auth:
      username: ${env:BACKEND_USERNAME}
      password: ${env:BACKEND_PASSWORD}

receivers:
  otlp:
    protocols:
      grpc:
        endpoint: otel-collector:4317
        tls:
          cert_file: /certs/server.crt
          key_file: /certs/server.key
          client_ca_file: /certs/ca.crt   # requires and verifies client certificates (mutual TLS)
          min_version: "1.3"
        auth:
          authenticator: bearertokenauth/ingest

exporters:
  otlp_http:
    endpoint: https://backend.example.com:4318
    tls:
      ca_file: /certs/ca.crt              # verifies the server
    auth:
      authenticator: basic_auth/backend

service:
  extensions: [bearertokenauth/ingest, basic_auth/backend]
```

- On a **server**, mutual TLS is `client_ca_file`. `ca_file` on a server is rejected at validation. A client adds
  `cert_file` and `key_file` to present its own certificate.
- On a **client**, `insecure: true` turns TLS off and sends telemetry and credentials in clear text.
  `insecure_skip_verify: true` accepts any certificate. Flag both in review.
- Mount certificates and keys read-only. `reload_interval` picks up rotated certificates.
- `bearertokenauth` also takes `filename` for a token in a mounted file. `basic_auth` on the server side takes
  `htpasswd.file` or `htpasswd.inline`; give `inline` an environment reference. `oidc` validates incoming JWTs, and
  `oauth2client` obtains tokens for an exporter.
- A `filter` rule that drops requests lacking a header value is not authentication. Do not write one.

## Redaction

Redact in the application first, then in the Collector before any exporter or connector.

```yaml
processors:
  attributes/scrub:
    actions:
      - key: http.request.header.authorization
        action: delete
      - key: user.email
        action: hash                  # stable pseudonym, not anonymization
  redaction/allowlist:
    allow_all_keys: false
    allowed_keys: [http.request.method, http.route, http.response.status_code, error.type]
    blocked_values:
      - "4[0-9]{12}(?:[0-9]{3})?"     # card-number-like values are masked in the keys that remain
    summary: silent                   # debug adds the names of redacted keys to the telemetry
  transform/scrub:
    error_mode: ignore
    log_statements:
      - replace_pattern(log.body, "[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}", "REDACTED_EMAIL")
        where IsString(log.body)
```

- **Prefer an allowlist.** With `allow_all_keys: false`, `redaction` deletes every attribute not in `allowed_keys`.
  With `true` it only masks `blocked_values` and `blocked_key_patterns`, and whatever the patterns miss passes.
- `redaction` covers span, log, and datapoint attributes, and a log body only when it is a map. Scrub string bodies
  with `transform`. It is Beta for traces and Alpha for metrics and logs.
- A hash of a low-entropy value such as an email address can be reversed by guessing. `redaction` accepts
  `hash_function: hmac-sha256` with `hmac_key: ${env:NAME}` (at least 32 bytes). Delete what nobody correlates on.
- Sensitive data hides in `url.full`, `db.query.text`, headers, exception messages, log bodies, and LLM prompts.
- Pattern rules miss formats nobody anticipated. Test with realistic records. Debug-level Collector logs and the
  `debug` exporter print attribute values, so treat their output as sensitive.
