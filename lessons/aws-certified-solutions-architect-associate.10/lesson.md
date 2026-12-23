# Choosing compute: EC2, containers or serverless

A scenario question describes a workload in a few sentences and offers EC2, containers, AWS Lambda and AWS Batch as answers. All of them could run the code; only one fits the requirements best. Four questions about the workload usually decide it.

## Four questions to ask

1. **How long does each task run?** Seconds, minutes or hours? Lambda stops at 15 minutes.
2. **How steady is the load?** Spiky and event-driven favours paying per request; busy around the clock favours paying for capacity.
3. **How much control is needed?** Operating system access, special hardware (such as GPUs) or licences tied to a server point to EC2.
4. **How much operational work will the team accept?** Patching and scaling servers, or none at all?

## The decision tree

| Workload | Service |
|---|---|
| Short, spiky, event-driven work that finishes within 15 minutes | **AWS Lambda** |
| Containers, no servers to manage, any run time | **AWS Fargate** with Amazon ECS or Amazon EKS |
| Large, steady container fleet, cost-sensitive | **ECS or EKS on EC2 capacity**, packed well and covered by Savings Plans |
| Full OS control, special hardware, server-bound licences | **Amazon EC2** |
| Large numbers of batch jobs running for hours | **AWS Batch** |
| A standard web app that should be running quickly | **AWS Elastic Beanstalk** |

## AWS Batch

AWS Batch runs batch jobs at any scale. You define **job definitions** (the container and resources), submit jobs to a **job queue**, and Batch provisions and scales **compute environments** on EC2 or Fargate. Compute environments can use **Spot** capacity, which greatly reduces the cost of interruptible work. You pay for the resources the jobs use; Batch itself has no extra charge.

## AWS Elastic Beanstalk

Elastic Beanstalk is a quick, managed platform for web applications. You upload code (for example a Java, Python, Node.js or .NET app, or a container), and it creates and manages the load balancer, Auto Scaling group, monitoring and deployments. The resources remain visible in your account, so you can adjust them. There is no extra charge for Elastic Beanstalk; you pay for the resources it creates.

## Key phrases

| Phrase | Usually points to |
|---|---|
| "Least operational overhead" | The managed or serverless option, even if another is slightly cheaper |
| "Without managing servers" | Lambda or Fargate |
| "Runs for hours" | Not Lambda: Fargate, Batch or EC2 |
| "Full control of the operating system" | Amazon EC2 |
| "Event-driven", "unpredictable traffic", "pay only when used" | Lambda |
| "Most cost-effective" for steady, long-running use | EC2 or ECS on EC2 with Savings Plans, or Spot for interruptible work |

## Moving a monolith step by step

1. Package the whole application, unchanged, as a container and run it on ECS (Fargate or EC2) behind an Application Load Balancer.
2. Split out one capability, such as image processing or search, into its own service, and add a listener rule that routes its paths to it.
3. Repeat one service at a time while the rest of the monolith keeps working. Each step is small and can be rolled back.

## Worked example

A media company has four workloads:

- **Thumbnail creation** on each upload, a few seconds each, very spiky: Lambda triggered by S3 events.
- **Video transcoding**, about three hours per file in a container: Fargate tasks started from a queue, or AWS Batch with Spot for large backlogs.
- **A licensed media server** whose licence is tied to cores on a specific server: EC2 (a Dedicated Host if the licence requires it).
- **The customer website**, steady and busy all day: ECS on EC2 capacity with a Compute Savings Plan.

## Try it

1. Pick three applications you know (at work or open source).
2. For each, answer the four questions and use the decision tree to choose a service.
3. Write one sentence justifying each choice using a key phrase from the table. Nothing is created, so there is nothing to clean up.

## Exam tips

- In scenario questions, "least operational overhead" usually beats a slightly cheaper self-managed option.
- Any task longer than 15 minutes rules out Lambda.
- "Batch processing at scale with Spot" points to AWS Batch.
- "Deploy a web app quickly without managing infrastructure details" often points to Elastic Beanstalk.
- "Full OS control" or "licences tied to hardware" points to EC2.

## Key terms

- **Operational overhead**: the work of running infrastructure: patching, scaling and monitoring.
- **Serverless**: compute where AWS manages the servers and you pay for use.
- **Compute environment**: the EC2 or Fargate capacity AWS Batch runs jobs on.
- **Monolith**: an application built and deployed as one unit.
- **Elastic Beanstalk environment**: the set of resources Beanstalk runs one app version on.
