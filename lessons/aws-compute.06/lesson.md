# Simpler ways to run applications: Amazon Lightsail, AWS Elastic Beanstalk and AWS Batch

A freelancer wants a small website with a predictable monthly price. A startup wants to deploy its web application without learning load balancers and scaling policies first. A research team has ten thousand simulations to run overnight. All three could build on **Amazon EC2** directly, but AWS has simpler services designed for exactly these jobs.

## Amazon Lightsail

**Amazon Lightsail** offers virtual private servers, managed databases, load balancers, storage and networking in **simple bundles at a predictable monthly price**.

- Choose a bundle (memory, CPU, storage and a data transfer allowance) and an image, such as Linux, Windows, WordPress or a LAMP stack.
- Good for small websites, blogs, simple web applications, test and development environments.
- Easy to start; if an application outgrows it, it can connect to or move towards other AWS services.

## AWS Elastic Beanstalk

**AWS Elastic Beanstalk** runs web applications for you. You upload your code, and it **provisions and manages** the Amazon EC2 instances, Auto Scaling, Elastic Load Balancing, health monitoring and platform updates.

- Supports platforms such as Java, .NET, Node.js, Python, PHP, Ruby, Go and Docker.
- You keep full control of the underlying resources if you need it, and you **pay only for the AWS resources** it creates; Elastic Beanstalk itself has no extra charge.
- A classic example of **platform as a service**.

## AWS Batch

**AWS Batch** runs **batch computing jobs** at any scale: simulations, data processing, rendering, financial risk models.

- You submit jobs to a **job queue**; AWS Batch plans, schedules and runs them, choosing the right amount of compute.
- It can use **Amazon EC2** (including Spot Instances for lower cost) or **AWS Fargate** capacity.
- No batch software or cluster of your own to install and manage.
- With a managed compute environment, AWS Batch scales compute down when no jobs are waiting, so you don't pay for idle servers.

## How they compare on effort

The more a service does for you, the less you control and the less you have to manage. Amazon EC2 gives the most control and the most work. Lightsail hides most choices behind a bundle. Elastic Beanstalk manages a full web environment but still shows you the resources. AWS Batch manages the queue and the compute for jobs. And AWS Lambda removes servers entirely.

## AWS Outposts

**AWS Outposts** brings AWS infrastructure and services into **your own data centre**, delivered and managed by AWS. It suits workloads that need very low latency to on-premises systems or must process data locally, while using the same AWS APIs and tools.

## Choosing a compute option

| Need | Simplest fit |
|---|---|
| Full control of the operating system and instance | **Amazon EC2** |
| A small site or server at a fixed monthly price | **Amazon Lightsail** |
| "Just run my web app" from uploaded code | **AWS Elastic Beanstalk** |
| Many queued batch jobs | **AWS Batch** |
| Short, event-driven code with no servers | **AWS Lambda** |
| Portable containerised services | **Amazon ECS**, **Amazon EKS**, **AWS Fargate** |
| AWS services inside your own data centre | **AWS Outposts** |

## Worked example

- The freelancer picks **Amazon Lightsail** with a WordPress image and a fixed monthly bundle.
- The startup uploads its Python web application to **AWS Elastic Beanstalk**, which creates instances in two Availability Zones behind a load balancer and scales them.
- The research team puts its simulations into an **AWS Batch** job queue that uses Spot Instances overnight.

## Try it

1. Open **Amazon Lightsail** from the console and look at the Create instance page: note the images and the monthly bundles.
2. Open **AWS Elastic Beanstalk** and look at the Create application page: note the platform list.
3. Cancel both without creating anything. Nothing to clean up.

## Exam tips

- "Simple virtual server or website with a predictable monthly price" points to **Amazon Lightsail**.
- "Upload code and AWS handles capacity, load balancing, scaling and health" points to **AWS Elastic Beanstalk**.
- "Run large numbers of batch jobs" points to **AWS Batch**.
- "Run AWS services on premises" points to **AWS Outposts**.

## Key terms

- **Bundle**: a Lightsail plan with fixed resources and a monthly price.
- **Platform**: in Elastic Beanstalk, the language and runtime your application runs on.
- **Job queue**: where AWS Batch holds jobs until compute is available.
