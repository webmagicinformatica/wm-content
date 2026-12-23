# Designing for the cloud: design for failure, loose coupling, automation and managed services

In a traditional data centre, a team might run one large, carefully looked-after server for years. It has a name, a maintenance window and a person who knows its quirks. When it fails, everything stops. Cloud systems are designed with different habits, and those habits show up again and again in the AWS Well-Architected Framework.

## Design for failure

Assume that anything can fail: a disk, a server, a network link, even a whole Availability Zone. Then design so that one failure does not stop the system.

- Run at least two copies of each component in **different Availability Zones**.
- Remove **single points of failure**: one database server, one network path, one person who knows the password.
- Use health checks so that failed parts are replaced automatically.

This habit belongs to the **reliability** pillar.

## Loose coupling

In a **tightly coupled** system, each part calls the next directly and waits. If the email service is slow, checkout is slow; if it fails, checkout fails. In a **loosely coupled** system, parts talk through something in the middle:

- **Amazon SQS** queues hold work until a consumer is ready.
- **Amazon SNS** topics send one message to many subscribers.
- **Amazon EventBridge** routes events to the services interested in them.

Each part can fail, scale or change without breaking the others. Loose coupling supports reliability and performance efficiency.

## Automation and infrastructure as code

Make changes with code instead of by hand. Describe servers, networks and permissions in templates with **AWS CloudFormation**, store them in version control, and apply them the same way in every environment. Changes become repeatable, reviewable and reversible, and recovery becomes "rebuild from the template". This is the heart of **operational excellence**.

## Use managed and serverless services

Patching servers, running database backups and installing operating systems are necessary but undifferentiated: they don't make your product better. **Managed services** such as **Amazon RDS**, **Amazon DynamoDB** and **AWS Lambda** let AWS do that work. Teams spend their time on customers instead, which supports **performance efficiency** and **cost optimization**.

## More principles, mapped to the pillars

| Principle | Main pillar |
|---|---|
| Design for failure, remove single points of failure | Reliability |
| Automate changes, use infrastructure as code, make small reversible changes | Operational excellence |
| Apply security at every layer, grant least privilege, keep traceability | Security |
| Use managed and serverless services, go global in minutes, experiment | Performance efficiency |
| Pay only for what you use, match supply to demand, measure efficiency | Cost optimization |
| Maximise utilisation, use managed services, reduce what you don't need | Sustainability |
| Scale horizontally; treat servers as disposable ("cattle, not pets") | Reliability and performance efficiency |

The **AWS Well-Architected Tool** in the console asks structured questions about a workload against these principles and produces an improvement plan.

## Worked example: from one server to a cloud design

A small company runs its whole web shop, database included, on one large server.

1. **Design for failure:** move the database to **Amazon RDS** with a standby in a second Availability Zone, and run the web tier on two instances in two Availability Zones behind a load balancer. If the main database's zone fails, RDS fails over to the standby automatically and the connection endpoint stays the same.
2. **Loose coupling:** send "order placed" messages to an **Amazon SQS** queue, so a slow email service no longer slows checkout.
3. **Automation:** describe the whole setup in an **AWS CloudFormation** template, so a new test environment takes minutes.
4. **Managed services:** backups and patching of the database are now done by AWS.

## Try it

1. Open the **AWS Well-Architected Tool** in the console and read the list of pillars on the Define workload page and the lens catalogue.
2. Cancel without creating a workload. Nothing to clean up.

## Exam tips

- "Single point of failure" or "survive the loss of a server" points to **design for failure** and multiple Availability Zones.
- "Decouple components" points to **Amazon SQS**, **Amazon SNS** or **Amazon EventBridge**.
- "Repeatable, consistent environments" points to **infrastructure as code** with **AWS CloudFormation**.
- "Reduce undifferentiated heavy lifting" points to **managed services**.
- Know which pillar a principle belongs to; questions often describe a practice and ask for the pillar.

## Key terms

- **Single point of failure**: one component whose failure stops the whole system.
- **Loose coupling**: components interact through queues, topics or events, not direct waiting calls.
- **Infrastructure as code (IaC)**: describing infrastructure in templates that tools apply.
- **Undifferentiated heavy lifting**: necessary work that doesn't set your product apart, such as patching.
