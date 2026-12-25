# Chaos engineering and game days: steady state, hypotheses and blast radius

You believe your service survives losing a pod: there are three replicas, a readiness probe and a load balancer. But have you ever watched it happen? Maybe the readiness probe is too slow, maybe the client retries too hard, maybe the cache warms up for two minutes. Chaos engineering finds out on a day you choose, instead of at 3 a.m. on a day the failure chooses.

## What chaos engineering is

**Chaos engineering** is running careful experiments that inject real failures into a system to find weaknesses before users do. It grew out of Netflix's **Chaos Monkey**, which randomly terminated instances in production so that engineers built services that tolerated it.

It is not "breaking things at random". It is the scientific method applied to resilience.

## The method

1. **Define steady state** using SLIs: for example, availability above 99.5% and p95 latency under 300 ms.
2. **Form a hypothesis**: "If one podinfo pod is killed, availability stays above 99.5% and no alert pages."
3. **Inject a failure**: kill the pod, add latency, fail a dependency.
4. **Compare** steady state during and after the fault with what you predicted.
5. **Learn**: if the hypothesis held, your confidence is earned. If it failed, you found a weakness cheaply. Fix it, then run the experiment again.

A failed hypothesis is a **successful experiment**: it found something real before users did.

## Start small, grow the blast radius

The **blast radius** is how much of the system (and how many users) an experiment can affect. Grow it only as confidence grows:

1. One pod, in a test or staging environment, for a short duration.
2. Several pods, or a node.
3. A dependency or a network path.
4. Production, a small share of traffic.
5. A whole zone.

Every experiment needs:

- an **abort switch** that stops the fault at once;
- **someone watching** the SLO dashboard, and the on-call team **told in advance**, so a page isn't mistaken for a real incident;
- **stop conditions** ("abort if the error rate passes 1%");
- for production, **agreement** from the service owners and enough **error budget** left.

## Failures worth trying

| Category | Examples |
|---|---|
| Compute | Kill pods, drain or lose a node, stress CPU or memory |
| Network | Add latency, drop packets, partition two services, slow DNS |
| Dependencies | Make a database or API return errors or time out |
| Resources | Fill a disk, exhaust file handles or connections |
| Time and certificates | Skew the clock, expire a certificate |
| Infrastructure | Lose a whole availability zone |

Choose faults that match **real incidents** you have had or fear: your postmortems are the best source of experiment ideas.

## Tools

- **Chaos Mesh** and **LitmusChaos**: CNCF projects for Kubernetes. Faults are custom resources such as `PodChaos` and `NetworkChaos`, with selectors, durations and schedules.
- **AWS Fault Injection Service** and **Azure Chaos Studio**: managed fault injection for cloud resources, with stop conditions tied to alarms.
- **Gremlin**: a commercial chaos platform.
- **Toxiproxy**: a proxy that adds network faults in integration tests.

A Chaos Mesh pod-kill experiment looks like this:

```yaml
apiVersion: chaos-mesh.org/v1alpha1
kind: PodChaos
metadata:
  name: kill-one-podinfo
  namespace: podinfo
spec:
  action: pod-kill
  mode: one
  selector:
    namespaces: [podinfo]
    labelSelectors:
      app.kubernetes.io/name: podinfo
```

A pod kill happens at once, so there's nothing left to stop. For faults that run over time, such as a `Schedule` of pod kills, a `pod-failure` or a `NetworkChaos` delay, deleting the resource ends the fault: that's your abort switch. Chaos Mesh can also pause a Schedule with an annotation.

## Game days

A **game day** practises the **people** side as well as the system. A team runs a planned scenario, such as "the payments dependency is down", and checks:

- did the **alert** fire, and page the right person?
- did the **runbook** work as written?
- were **roles** (incident commander, communications) clear?
- did **status updates** go out on time?

Plan the scenario, tell stakeholders, keep a facilitator who can stop it, and finish with a **debrief**. Some teams run a "wheel of misfortune", where a facilitator replays an old incident and a new on-call engineer talks through the response.

## Results go into the backlog

Treat findings like postmortem action items: specific, owned and dated. Then **automate** experiments that passed, so they keep running in a pipeline or on a schedule and catch regressions.

## Try it

1. Write a hypothesis for one of your services in the form "If X fails, SLI Y stays above Z."
2. List the abort switch, the stop condition and who is watching.
3. Plan a one-hour game day around one scenario from a past incident.

## Common mistakes

- Starting in production with a large blast radius.
- Running an experiment with no hypothesis and no steady state to compare against.
- No abort switch, or nobody watching.
- Treating a failed hypothesis as a failure and not fixing what it found.

## Key terms

- **Chaos engineering**: experiments that inject failures to find weaknesses.
- **Steady state**: normal behaviour, measured by SLIs.
- **Hypothesis**: a prediction of how the system will behave under a fault.
- **Blast radius**: how much of the system an experiment can affect.
- **Game day**: a planned exercise that tests systems and people together.
