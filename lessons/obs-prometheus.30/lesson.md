# The blackbox exporter: probing endpoints from the outside

Every metric from your web service looks healthy: low latency, no errors. Yet customers say the site is down. The certificate expired an hour ago, or DNS points to the wrong address, and the service never sees those requests at all. To catch this you need to look from the outside, the way a user does. The blackbox exporter does exactly that.

## Whitebox and blackbox monitoring

- **Whitebox monitoring** uses metrics from inside a system: client library metrics, exporters, logs. It tells you why something is slow or failing.
- **Blackbox monitoring** tests a system from outside, with no knowledge of its insides: can I connect, does the page return 200, how long does it take, when does the certificate expire? It tells you what a user sees.

You want both. Whitebox metrics find causes; blackbox probes confirm symptoms, including failures that happen before a request ever reaches your code: an expired certificate, a wrong DNS record, a firewall rule or a load balancer that sends traffic nowhere. A probe from a second location also tells you whether a problem is local or affects everyone.

## How the blackbox exporter works

The blackbox exporter listens on port 9115. Unlike most exporters, it doesn't watch one fixed system. Prometheus tells it, on every scrape, **what to probe** and **how**:

```text
GET http://blackbox-exporter:9115/probe?target=https://example.com&module=http_2xx
```

The exporter runs the probe right then and answers with metrics about the result.

### Modules

The "how" is a **module**, defined in the exporter's configuration file (`blackbox.yml`). Each module names a **prober** (`http`, `tcp`, `icmp`, `dns`, `grpc`) and its options:

```yaml
modules:
  http_2xx:
    prober: http
    timeout: 5s
    http:
      valid_status_codes: [200]
  tcp_connect:
    prober: tcp
  icmp:
    prober: icmp
  dns_example:
    prober: dns
    dns:
      query_name: example.com
      query_type: A
```

If you leave out `valid_status_codes`, any 2xx status counts as success. The configuration shipped with the exporter already defines `http_2xx`, `tcp_connect` and `icmp`, among others; a DNS module you write yourself, and its target is the DNS server to ask. ICMP probes need extra privileges to open raw sockets, so check the README if they fail in a container.

## The multi-target exporter pattern

Prometheus normally scrapes the address of each target. Here you list the **things to probe** as targets, and use relabeling to turn each one into a URL parameter while the scrape goes to the exporter:

```yaml
scrape_configs:
  - job_name: blackbox
    metrics_path: /probe
    params:
      module: [http_2xx]
    static_configs:
      - targets:
          - https://example.com
          - https://www.example.org
    relabel_configs:
      - source_labels: [__address__]
        target_label: __param_target
      - source_labels: [__param_target]
        target_label: instance
      - target_label: __address__
        replacement: blackbox-exporter:9115
```

Step by step, for the target `https://example.com`:

1. `__address__` starts as `https://example.com`.
2. Rule one copies it into `__param_target`. Any label starting with `__param_` becomes a URL parameter, so the scrape URL gets `?target=https://example.com`.
3. Rule two copies it into `instance`, so your series are labelled with the site, not the exporter.
4. Rule three replaces `__address__` with the exporter's address.
5. Prometheus calls `http://blackbox-exporter:9115/probe?module=http_2xx&target=https://example.com`.

This is the **multi-target exporter pattern**. The SNMP exporter works the same way.

## Key metrics

| Metric | Meaning |
|---|---|
| `probe_success` | 1 if the probe succeeded, 0 if it failed |
| `probe_duration_seconds` | how long the whole probe took |
| `probe_http_status_code` | the HTTP status the target returned |
| `probe_ssl_earliest_cert_expiry` | Unix time when the earliest-expiring certificate in the chain expires |

Remember that `up` here only says the exporter answered. A failed probe still gives `up` 1 and `probe_success` 0, so alert on `probe_success`.

## Worked example: certificate expiry

`probe_ssl_earliest_cert_expiry` is a timestamp, so subtract the current time to get the time left:

```promql
probe_ssl_earliest_cert_expiry - time() < 86400 * 14
```

86,400 is the number of seconds in a day, so this returns every site whose certificate expires within 14 days. Use it as an alert expression, or divide by 86400 to graph days left:

```promql
(probe_ssl_earliest_cert_expiry - time()) / 86400
```

## Test a probe by hand

When a probe fails, call the exporter yourself with `debug=true`:

```bash
curl "http://localhost:9115/probe?target=https://example.com&module=http_2xx&debug=true"
```

The answer shows the probe's log (DNS lookup, connection, TLS, status code) followed by the metrics, which usually points straight at the problem.

## Try it

1. Run `docker run -d --name bb -p 9115:9115 prom/blackbox-exporter:v0.30.0`.
2. Run `curl "localhost:9115/probe?target=https://example.com&module=http_2xx"` and find `probe_success` and `probe_http_status_code`.
3. Repeat with `&debug=true` and read the probe log.
4. Clean up with `docker rm -f bb`.

## Exam tips

- Blackbox monitoring tests from outside, as a user would; whitebox uses internal metrics.
- In the multi-target pattern, `__address__` goes to `__param_target`, then to `instance`, and `__address__` is set to the exporter.
- `probe_success` is the metric to alert on, not `up`.
- Certificate checks subtract `time()` from `probe_ssl_earliest_cert_expiry`.

## Key terms

- **Probe**: one test of an endpoint, run when Prometheus scrapes the exporter.
- **Module**: a named probe configuration in `blackbox.yml`.
- **Multi-target exporter**: an exporter that receives its target as a URL parameter.
- **`__param_<name>`**: a label that becomes a URL parameter of the scrape.
