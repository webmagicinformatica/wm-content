# Continuous profiling: Grafana Pyroscope and OpenTelemetry profiles

Your traces show that `POST /checkout` spends 600 milliseconds inside the checkout service itself. No database call, no downstream service: just "time in my service". Metrics say CPU is high. But which function is burning it? Traces stop at the edge of your code. **Profiles** go inside it. A trace tells you which room in the house is cold; a profile shows which window is open.

## What profiling is

A **profile** shows where a program spends a resource, broken down by function and call stack:

- **CPU**: which functions are running on the processor;
- **memory**: which functions allocate memory, or hold it;
- other types, depending on the language: wall-clock time, lock contention, goroutines and more.

Profilers usually **sample**: many times a second they record the current call stack, then count how often each stack appears. **Continuous profiling** runs this all the time in production, at low overhead, and stores the results so you can look at any time range, including the moment of an incident, and compare it with a normal one.

## Reading a flame graph

A **flame graph** draws all sampled stacks at once:

- each box is a **function**; the box below or above it (depending on orientation) is its **caller**;
- **width** is the share of samples that included that function, so a wide box is where the time went;
- the horizontal order is not time; boxes are usually sorted by name;
- in the classic layout the root is at the bottom and stacks grow upward; Grafana and Pyroscope draw it the other way up, with the root at the top. The reading rules are the same.

Look for **wide plateaus**: a wide box with few or no child boxes (the functions it calls) is a function spending time in its own code. A wide box with many narrow children is spending time in what it calls.

Next to the graph, a **table** lists functions by **self** time (in the function's own code) and **total** time (including its callees). A big gap between the two means the cost is further down the stack.

## Grafana Pyroscope

**Grafana Pyroscope** is an open source continuous profiling database, queried from Grafana. Data gets in three ways:

| Method | How | Good for |
|---|---|---|
| **SDK (push)** | A Pyroscope SDK in the application sends profiles | Languages with SDK support; adds labels from code |
| **Alloy (pull)** | Grafana Alloy scrapes `pprof` endpoints, such as Go's `/debug/pprof` | Services that already expose pprof |
| **eBPF** | Alloy's eBPF profiler samples every process on a Linux host | Whole-host CPU profiles with no code change |

In Grafana, the profiles view lets you choose a service, a profile type and a time range, and filter by labels. The **comparison (diff) view** puts two time ranges side by side and colours functions that grew or shrank, so "what changed since yesterday?" has a direct answer.

## Span profiles

**Span profiles** link traces and profiles. In supported languages, the profiler tags samples with the current span id, so from a slow span in a trace you can open the profile of exactly the code that ran during that span. In Grafana, the Tempo data source's trace-to-profiles setting adds the link.

## OpenTelemetry profiles

**Profiles** are OpenTelemetry's fourth signal, after traces, metrics and logs:

- in **public alpha** since March 2026;
- the Collector supports receiving and exporting profiles (from version 0.148);
- an OpenTelemetry **eBPF profiler** collects whole-host profiles without code changes.

Alpha means formats and components can still change. Experiment with it, but don't depend on it for critical production use yet; check the OpenTelemetry status page before you do.

## When profiling pays off

- **Cost**: CPU or memory use is high and you want to reduce instances or limits.
- **A slow endpoint** whose traces show only "time in my service".
- **A regression** after a release: the diff view shows which functions grew.
- **Memory growth** that ends in out-of-memory restarts.

## Worked example: a wide box

1. The checkout service's CPU doubles after a release.
2. In Grafana's profiles view, you select the checkout service, the CPU profile type and the last hour. The flame graph has one wide plateau: `render_receipt` calling `json.dumps` with almost no child boxes.
3. The comparison view, last hour against the same hour yesterday, shows `render_receipt` in red: it is new in the hot path.
4. The code now builds the full receipt JSON on every request instead of once. Caching it brings CPU back down, and the next diff shows it.

## Try it

1. Read the "Get started" page of the Grafana Pyroscope documentation and note the three ways to send profiles.
2. If you run a Go service, open its `/debug/pprof/` page (when the `net/http/pprof` package is imported) to see the profile types it exposes.
3. Open any flame graph example in the Pyroscope documentation and find the widest box with no child boxes.

Nothing to clean up: these steps only read.

## Common mistakes

- Reading the horizontal order of a flame graph as time.
- Confusing total time with self time.
- Profiling only on a laptop instead of in production, where the real load is.
- Treating OpenTelemetry profiles as production-ready.
- Running eBPF profilers without reviewing their elevated privileges.

## Key terms

- **Profile**: where a program spends CPU, memory or time, by call stack.
- **Continuous profiling**: profiling all the time in production at low overhead.
- **Flame graph**: a chart of sampled stacks where width is share of samples.
- **Self and total time**: time in a function's own code, and including its callees.
- **Span profile**: a profile linked to a specific trace span.
