# Quality and reliability in production: chaos engineering, load testing and penetration testing

A design review says the application survives the loss of a zone. The diagram shows three zones, a regional database and a load balancer. But nobody has ever switched a zone off. The first real test happens during a real outage, at night, and the failover takes forty minutes because a configuration value still pointed at one zone. Reliability that has never been tested is a hope, not a property. Controlled experiments turn it into evidence.

## Measuring quality

- **SLOs and error budgets**: an SLO sets the target, such as 99.9% of requests succeeding over 30 days. The **error budget** is what is left: 0.1%, or about 43 minutes of full downtime in 30 days. When the budget is spent, reliability work comes before new features.
- **Defect rates**: bugs found in production per release, and escaped defects.
- **DORA metrics** of software delivery performance (the four key metrics; DORA now adds a fifth, deployment rework rate):
  - **deployment frequency**,
  - **lead time for changes**,
  - **change fail rate**: the share of deployments that cause a failure in production,
  - **failed deployment recovery time**: how long it takes to recover from a failed deployment.

High-performing teams deploy often *and* fail less, because small, automated changes are safer.

## Chaos engineering

Chaos engineering is running **controlled experiments** that inject failure to check that the system behaves as you expect.

1. **Hypothesis**: "If zone A fails, the SLO stays green and no data is lost."
2. **Small blast radius**: start in a test environment or with a small share of production traffic; have a way to stop at once.
3. **Inject failure**: stop VMs, drain nodes in one zone, add latency, fail over a database, or fail a dependency.
4. **Observe**: SLOs, error rates, latency, alerts and how people respond.
5. **Learn**: fix weak points and repeat.

A **game day** is a planned session where the team runs such experiments together, often including the people side: was the right person paged, was the runbook right?

## Load testing

- Test in a **production-like** environment, with realistic data and traffic patterns, using tools such as Locust or JMeter.
- Check that **autoscaling** reacts in time, and find the limits: instance maximums, connection pools and database capacity.
- Check **quotas** before the test and before real peaks; request increases early.
- Find the breaking point, not just the expected peak.

## Penetration testing

- You may run penetration tests against **your own** Google Cloud resources without asking Google first, as long as you follow the **Acceptable Use Policy** and the Terms of Service. Test only your projects, never other customers or Google's own infrastructure.
- **Web Security Scanner**, part of Security Command Center, crawls your App Engine, Compute Engine and GKE web applications and reports common vulnerabilities, such as cross-site scripting and outdated libraries. Check the documentation for which scans each Security Command Center tier includes.

## Fault injection with Cloud Service Mesh

Cloud Service Mesh can inject faults into service-to-service traffic without changing code: **delays** to test timeouts, and **aborts** (error responses) to test retries and fallbacks, for a percentage of requests.

```yaml
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: ratings
spec:
  hosts:
  - ratings
  http:
  - fault:
      delay:
        percentage:
          value: 10
        fixedDelay: 3s
    route:
    - destination:
        host: ratings
```

Here 10% of calls to the `ratings` service wait 3 seconds, so you can see whether callers time out gracefully.

## Using the results

- **Fix weak points**: hard-coded zones, missing timeouts, retries without backoff, single points of failure.
- **Update runbooks** with what actually worked.
- **Adjust SLOs** and alerts when they proved too loose or too strict.
- Repeat experiments after major changes.

## Worked example: a zone-failure game day

A health records application has a 99.9% availability SLO. It runs on a regional GKE cluster across three zones behind a load balancer, with a Cloud SQL high-availability instance.

1. Hypothesis: losing one zone keeps the SLO green and loses no committed data.
2. In a production-like environment with synthetic load, cordon and drain the nodes in one zone: `kubectl cordon -l topology.kubernetes.io/zone=us-central1-a`, then drain them.
3. Fail over the database: `gcloud sql instances failover records-db`.
4. Watch the SLO dashboard: traffic shifts to the other zones and the error rate stays inside the budget.
5. The experiment finds one batch job pinned to the failed zone; it is fixed and the runbook updated.

## Try it

Test Cloud Run's limits cheaply.

1. Deploy a sample with a low limit: `gcloud run deploy load-demo --image=us-docker.pkg.dev/cloudrun/container/hello --region=us-central1 --allow-unauthenticated --max-instances=1 --concurrency=1`
2. Get the URL: `URL=$(gcloud run services describe load-demo --region=us-central1 --format="value(status.url)")`
3. Send 200 requests, 50 at a time, and count status codes: `seq 200 | xargs -P 50 -I{} curl -s -o /dev/null -w "%{http_code}\n" $URL | sort | uniq -c`
4. Compare with `--max-instances=5`; you may see fewer errors or lower latency. Look at the service's metrics in the console.
5. Clean up: `gcloud run services delete load-demo --region=us-central1`.

## Exam tips

- "Prove the design survives a zone failure" points to a chaos experiment or game day with a hypothesis and small blast radius.
- Penetration testing your own projects needs no notice to Google, but must follow the Acceptable Use Policy.
- Error budgets decide when reliability work comes before features.
- Change fail rate is a DORA metric of quality in delivery.

## Key terms

- **Error budget:** the unreliability an SLO allows.
- **Blast radius:** how much an experiment or failure can affect.
- **Game day:** a planned team session of failure experiments.
- **Fault injection:** deliberately adding delays or errors.
