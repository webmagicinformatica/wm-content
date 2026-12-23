# Developer tools, frontend and IoT: CodeBuild, CodePipeline, X-Ray, AWS Amplify and AWS IoT Core

A team writes code, builds and tests it, releases it, watches it run, and often puts a web or mobile app in front of it. Some teams also connect devices such as sensors. AWS has a managed service for each step, so the team doesn't run its own build servers or message brokers. Each one is pay-as-you-go, so a small team pays little while it is small.

## Build: AWS CodeBuild

**AWS CodeBuild** is a managed **build service**. It takes source code, **compiles** it, **runs tests** and produces **packages** ready to deploy, such as a container image or a zip file. There are no build servers to manage: CodeBuild starts a fresh environment for each build, runs many builds in parallel, and you **pay per build minute**.

## Release: AWS CodePipeline

**AWS CodePipeline** automates the **release process**. A pipeline is a series of **stages**: **source** (a code change is pushed), **build** (often CodeBuild), **test**, and **deploy** (for example to Amazon EC2, AWS Lambda, Amazon ECS or with AWS CloudFormation). Every change follows the same steps, which is **continuous delivery**: releases become small, frequent and repeatable instead of large and risky.

## Trace: AWS X-Ray

In a distributed application, one user request may pass through an API, several functions and a database. **AWS X-Ray** **traces requests** as they travel through these services and draws a **service map**, so you can find which part is **slow or failing**. AWS recommends **OpenTelemetry** as the way to instrument code for tracing, and X-Ray can receive those traces.

## Writing code: CLI, SDKs and AI help

- The **AWS CLI** runs AWS commands from a terminal or script.
- The **AWS SDKs** let programs in languages such as Python, Java and JavaScript call AWS services.
- For AI coding help, **Kiro** is AWS's path forward from the **Amazon Q Developer IDE plugins**, which reach **end of support on 30 April 2027**.

## Frontend: AWS Amplify

**AWS Amplify** helps teams **build, host and deploy full-stack web and mobile apps**. It connects to a code repository and deploys every change, hosts the site, and adds backend features such as **authentication** (sign-in) and **data** storage without the team wiring up each service by hand.

## Devices: AWS IoT Core

**AWS IoT Core** **connects devices securely** to AWS, such as sensors, meters and machines. Devices send messages, usually over the lightweight **MQTT** protocol, and IoT Core **routes** them with rules to services like Amazon S3, AWS Lambda or Amazon DynamoDB. Each device authenticates with its own certificate.

## Choosing

| Need | Service |
|---|---|
| Compile code and run tests | AWS CodeBuild |
| Automate the steps from commit to deploy | AWS CodePipeline |
| Find the slow or failing part of a request | AWS X-Ray |
| Build and host a web or mobile app with sign-in | AWS Amplify |
| Connect sensors and route their messages | AWS IoT Core |

## Worked example

A farm-tech start-up fits soil sensors that send readings to **AWS IoT Core**, which stores them in Amazon DynamoDB. Farmers use a mobile app built and hosted with **AWS Amplify**. Each code change runs through **AWS CodePipeline**, which uses **AWS CodeBuild** to test it before deploying. When the app slows down, **AWS X-Ray** shows the delay is in one Lambda function.

## Try it

1. Open the **AWS CodePipeline** console and choose **Create pipeline** to see the source, build and deploy stages. Cancel before creating it.
2. Open **AWS IoT Core** and look at **Connect one device** to see the steps. Don't create anything.
3. Nothing to clean up.

## Exam tips

- "Compile and test code" means **CodeBuild**; "automate the release" or "continuous delivery" means **CodePipeline**.
- "Trace requests" or "find bottlenecks across services" means **X-Ray**, not CloudWatch alone.
- "Host a web or mobile app with authentication" means **AWS Amplify**.
- "Connect IoT devices" or "MQTT" means **AWS IoT Core**.

## Key terms

- **Continuous delivery**: every change goes through the same automated release steps.
- **Trace**: the path of one request through many services.
- **MQTT**: a lightweight messaging protocol for devices.
