# DevOps and SRE for leaders: SLIs, SLOs, SLAs and error budgets

In many companies, the developers want to release new features quickly and the operations team wants nothing to change,
because every change might break something. Each side thinks the other is the problem. DevOps and Site Reliability
Engineering (SRE) end that argument by giving both sides shared goals, shared measurements and a fair rule for when to
move fast and when to slow down.

## DevOps

**DevOps** is a culture and set of practices in which development and operations teams **share responsibility** for
building and running software. Key ideas:

- automate building, testing and releasing (CI/CD);
- release **small changes often**, so each one is easy to check and roll back;
- measure everything, and learn from failures without blame.

## Site Reliability Engineering

**Site Reliability Engineering (SRE)** is Google's way of running services. It treats operations as a software
engineering problem: automate repetitive work, set **measurable reliability targets**, and share ownership of
reliability between developers and operators. SRE is often described as one concrete way to put DevOps into practice.

## SLI, SLO and SLA

| Term | What it is | Example |
|---|---|---|
| **SLI** (service level indicator) | A measurement of the user's experience | The share of checkout requests served in under 300 ms |
| **SLO** (service level objective) | The **internal target** for an SLI over a period | 99.9% of requests under 300 ms over 30 days |
| **SLA** (service level agreement) | An **external contract** with customers, with consequences if missed | 99.5% availability, or service credits are paid |

The **SLA is set looser than the SLO**. The internal target is stricter, so the team notices and fixes problems long
before the contract with customers is at risk.

## Error budgets

If the SLO is 99.9%, then 0.1% of requests are allowed to fail or be slow. That allowance is the **error budget**:
100% minus the SLO. Over 30 days, a 99.9% availability target allows about 43 minutes of downtime.

The error budget turns reliability into a shared decision rule:

- **Budget remaining**: the service is reliable enough, so the team can ship features and take reasonable risks.
- **Budget spent**: the team slows down feature releases and focuses on reliability until the service is back within its
  target.

Developers and operators no longer argue about whether to release; the data decides.

## Why 100% is the wrong target

Aiming for 100% reliability sounds responsible, but it is the wrong goal:

- Each extra "nine" costs much more than the last, in infrastructure and in engineering time.
- Users can't tell the difference beyond a point, because their own networks and devices fail more often.
- Changes are the main source of failures, so a 100% target means almost never releasing, which slows innovation.

The right target is the one that keeps users happy at a sensible cost.

## A worked example

An online bookshop defines an SLI: the share of checkout requests that succeed in under 300 ms. It sets an SLO of 99.9%
over 30 days and offers business customers an SLA of 99.5%. In the first two weeks, a bad release causes a slowdown that
uses most of the month's error budget. The team pauses new features, adds automated performance tests to the release
pipeline, and resumes feature work once the service is comfortably within its budget. The SLA was never at risk, because
the stricter SLO raised the alarm first.

## Try it

1. Pick a service you use every day, such as a music app or a bank app.
2. Write one SLI that captures whether you are happy with it.
3. Choose an SLO for it, and work out what the error budget allows over 30 days.

## Exam tips

- **SLI** measures, **SLO** is the internal target, **SLA** is the external contract with consequences.
- The **SLA is looser than the SLO**.
- **Error budget = 100% minus the SLO**; budget left means ship, budget spent means fix reliability.
- **100% reliability** is the wrong target: too costly and too slow.

## Key terms

- **DevOps**: shared responsibility and automation across development and operations.
- **SRE**: running services with software engineering and measurable targets.
- **SLI / SLO / SLA**: indicator / objective / agreement.
- **Error budget**: the amount of unreliability an SLO allows.
