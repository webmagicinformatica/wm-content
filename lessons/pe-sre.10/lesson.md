# Designing for failure: timeouts, retries, circuit breakers, load shedding and graceful degradation

Your product page calls a recommendations service. One afternoon that service slows from 50 milliseconds to 30 seconds. Nothing has failed outright, yet within minutes the product page stops responding too: every request waits for recommendations, the page's workers fill up, and the whole shop goes down because of a panel most users never scroll to. Resilient systems are designed so that one slow or broken part degrades the service instead of taking it down.

## Timeouts: every call needs one

A call with no timeout can wait forever. While it waits it holds a thread, a connection or memory, and under load those run out. So:

- Every network call (HTTP, database, cache, queue) gets a **timeout**.
- A caller's timeout should be **longer** than the timeouts of what it calls, and the whole chain should fit inside the user's patience. If the page must answer in 2 seconds, a 30-second database timeout makes no sense.
- Many systems pass a **deadline** along with the request, so downstream services stop working on requests nobody is waiting for.

## Retries: helpful, and dangerous

Many failures are brief, so retrying helps. But:

- Retry only **safe, idempotent** operations (a read, or a write with an idempotency key), never a payment that might have succeeded.
- Use **exponential backoff with jitter**: wait longer after each try (for example 100 ms, 200 ms, 400 ms), plus a random amount, so thousands of clients don't retry at the same instant.
- Set a **retry budget**: retries may add at most, say, 10% extra load.
- Retry at **one layer only**. If the browser, the gateway, the service and the client library each make up to three attempts, one failing call becomes 81 attempts. That is a **retry storm**, and it can keep a recovering service down.

## Circuit breakers and bulkheads

A **circuit breaker** watches calls to a dependency. When too many fail, it "opens" and fails new calls immediately, without trying, for a cool-down period. Then it lets a few calls through ("half-open"); if they succeed, it closes again. This protects both your service (no waiting on a dead dependency) and the dependency (no flood while it recovers).

A **bulkhead** gives each dependency its own limited pool of threads or connections, like the watertight compartments in a ship. If recommendations hang, only the recommendations pool fills up; checkout still has its own.

## Load shedding and rate limiting

When demand is higher than capacity, it is better to serve most users well than everyone badly:

- **Rate limiting** caps how many requests a client can send (answer `429 Too Many Requests`).
- **Load shedding** rejects excess work early and cheaply (`503 Service Unavailable`) when the service is saturated, so the requests it accepts still meet the SLO.
- **Prioritise**: shed background jobs and anonymous browsing before checkout and logged-in users.

## Graceful degradation

Decide in advance what the service does when a dependency is down:

- serve **cached** or slightly stale data;
- return a **partial** page, hiding the recommendations panel;
- **queue** writes and process them later;
- switch off expensive features with a **feature flag**.

## Health checks that tell the truth

On Kubernetes, a **readiness probe** decides whether a pod receives traffic. It should say "this instance can serve", not "every dependency is healthy". If readiness checks the database and the database blips, every pod goes unready at once and the service drops all traffic, including requests that didn't need the database. Keep **liveness** checks even simpler: only "this process is stuck and needs a restart".

## Where these patterns live

- In **libraries** in your code (most languages have resilience libraries for retries and circuit breakers).
- In a **service mesh** such as Istio or Linkerd, which can add timeouts, retries and outlier detection without code changes.
- In an **API gateway** or load balancer for rate limiting.

Wherever they live, test them: a chaos experiment that slows a dependency is the only real proof that the timeouts and fallbacks work.

## Try it

1. Draw one request path in a service you know, with every network call.
2. Write down the timeout for each call, and check each is shorter than its caller's.
3. Find every place that retries, and count the worst-case attempts for one failing call.
4. Decide what the page should show if its least important dependency is down.

## Common mistakes

- Calls with no timeout, or default timeouts of minutes.
- Retries at every layer, multiplying load during an outage.
- Readiness probes that check shared dependencies, taking every pod out together.
- Fallbacks that were never tested and fail when needed.

## Key terms

- **Timeout**: the longest a call may take before giving up.
- **Exponential backoff with jitter**: growing, randomised waits between retries.
- **Circuit breaker**: stops calling a failing dependency for a while.
- **Load shedding**: rejecting excess work early to protect the work you accept.
- **Graceful degradation**: serving a reduced but useful response when parts fail.
