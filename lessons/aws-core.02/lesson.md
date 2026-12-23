# The AWS Well-Architected Framework: six pillars and the trade-offs between them

Two architects review the same design. One says it is too expensive; the other says it is not resilient enough. Both can be right. The AWS Well-Architected Framework gives teams a shared way to judge a design and to discuss what each choice costs. Picture a temple resting on six pillars: weaken one and the whole building leans.

## What the framework is

The framework is a set of best practices that AWS has gathered from reviewing a very large number of customer workloads. It is organised into **six pillars**. Each pillar has design principles, best practices and a list of questions you can ask about any workload. It does not prescribe services; it describes what a good design should achieve, so you can check your own choices against it.

## The six pillars

| Pillar | Focus | One design principle |
|---|---|---|
| Operational excellence | Running, monitoring and improving the workload | Automate changes (for example with infrastructure as code), make small reversible changes |
| Security | Protecting data, systems and identities | Apply security at all layers |
| Reliability | Recovering from failure and meeting demand | Scale horizontally to increase availability |
| Performance efficiency | Using resources efficiently as demand changes | Use managed services and serverless designs |
| Cost optimization | Delivering business value at the lowest price | Adopt a consumption model: pay only for what you use |
| Sustainability | Reducing environmental impact | Maximize utilization |

A few points about each:

- **Operational excellence** is about people and process as well as code: runbooks, observability, and learning from incidents.
- **Security** includes identity, detection, network and data protection, and incident response.
- **Reliability** relies on testing recovery, automating recovery and not guessing capacity.
- **Performance efficiency** means choosing the right resource type and size, and experimenting as demand changes.
- **Cost optimization** means measuring spend, attributing it to owners and removing waste.
- **Sustainability** favours right-sized, highly utilised resources and managed services that share infrastructure.

## Trade-offs between pillars

The pillars often pull in different directions. Good architects make the trade-offs deliberately and record why.

| Choice | What you gain | What it costs |
|---|---|---|
| Run in three Availability Zones instead of one | Reliability | More instances and some cross-AZ data charges |
| Add a cache in front of a database | Performance | Another component to operate, and possible stale data |
| Use Spot Instances | Cost | Capacity can be interrupted, so the work must tolerate stops |
| Encrypt and inspect all traffic | Security | Some latency and extra cost |

Security is usually not traded away. The other pillars are balanced according to what the business needs.

## The AWS Well-Architected Tool

The **AWS Well-Architected Tool** in the AWS Management Console runs a structured review:

1. **Define a workload**: name, environment, Regions and owners.
2. **Answer the questions** for each pillar. Each question lists best practices you can tick.
3. **Review the risks.** The tool marks high and medium risks where your answers fall short.
4. **Build an improvement plan**, and save **milestones** to see progress over time.

**Lenses** add questions for a type of workload (for example serverless applications) or an industry. The framework's own questions form the default lens.

## How design questions use the pillars

Architecture questions often signal the winning pillar with a phrase:

- **MOST cost-effective**: the cheapest option that still meets every stated requirement. An option that is cheaper but misses a requirement is wrong.
- **LEAST operational overhead**: managed and serverless services and automation, even if a self-managed option might be a little cheaper.
- **Highly available** or **fault tolerant**: several Availability Zones and no single point of failure.
- **Most secure**: least privilege, encryption, private connectivity.

Read the requirement phrase first, then check each option against all the stated constraints.

## Worked example

A team runs a reporting application on one large EC2 instance in one AZ. A review finds:

- Reliability: a single point of failure. Fix: two smaller instances in two AZs behind a load balancer (scale horizontally).
- Cost: the large instance is idle at night. Fix: Auto Scaling to match demand.
- Operational excellence: changes are made by hand. Fix: define the stack as infrastructure as code.

The new design costs about the same, is more resilient and is easier to change.

## Try it

1. In the console, search for **Well-Architected Tool** and open it.
2. Choose **Define workload**, enter a name such as `demo-review`, pick an environment and a Region, and save.
3. Start reviewing and answer three or four questions in the Reliability pillar. Notice which best practices are listed.
4. Open the **Improvement plan** to see the risks your answers created.
5. Clean up: delete the `demo-review` workload. The tool itself has no charge.

## Exam tips

- "MOST cost-effective" never means "cheapest at any price": every stated requirement must still be met.
- "LEAST operational overhead" favours managed, serverless and automated options over self-managed ones.
- Highly available designs span several Availability Zones; resilience to a Regional failure needs a second Region.
- Spot Instances fit interruptible, flexible work, not a steady database or a critical single server.

## Key terms

- **Pillar**: one of the six areas of the framework.
- **Design principle**: a short rule of good practice within a pillar.
- **Lens**: an extra set of questions for a workload type or industry.
- **Milestone**: a saved snapshot of a review, used to track improvement.
- **Trade-off**: improving one quality at the expense of another.
