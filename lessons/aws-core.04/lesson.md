# Cloud models: IaaS, PaaS and SaaS, and cloud, hybrid and on-premises deployments

Two teams both say they "use the cloud". One rents virtual servers and patches every operating system itself. The other signs in to a finished web application and never sees a server. Both are right: they are using different **service models**. And a third team keeps half its systems in its own building and half on AWS, which is a different **deployment model**. Knowing both sets of words makes cloud conversations, and cloud questions, much easier.

## Service models: how much you manage

Every application sits on a stack of layers: the physical hardware, virtualisation, the operating system, the runtime, the application, and your data. The service model says which layers the provider runs and which you run.

| Layer | On premises | IaaS | PaaS | SaaS |
|---|---|---|---|---|
| Your data and access | You | You | You | You |
| Application | You | You | You | Provider |
| Runtime and middleware | You | You | Provider | Provider |
| Operating system | You | You | Provider | Provider |
| Virtualisation, servers, network | You | Provider | Provider | Provider |
| Facilities | You | Provider | Provider | Provider |

- **Infrastructure as a service (IaaS)** gives you the basic building blocks: virtual servers, storage and networks. You manage the operating system and everything above it. On AWS: **Amazon EC2** (virtual servers), **Amazon EBS** (disks) and **Amazon VPC** (your private network). IaaS gives the most control and the most work.
- **Platform as a service (PaaS)** runs the platform for you. You bring your code or your data. On AWS: **AWS Elastic Beanstalk** (upload a web application and it runs it), **Amazon RDS** (a database without managing its server). **AWS Lambda** goes further: you bring only a function, and AWS runs everything else. This is often called **serverless**.
- **Software as a service (SaaS)** is a finished application you use, usually through a browser. On AWS: **Amazon WorkSpaces** (virtual desktops), **Amazon Connect** (a contact centre), and many third-party products sold through AWS Marketplace.

Whatever the model, **your data and who can access it stay your responsibility**. The more managed the service, the less you operate, but you never hand over your data.

An everyday way to remember it: IaaS is renting a kitchen, PaaS is ordering a meal kit, and SaaS is eating at a restaurant.

## Deployment models: where it runs

| Model | What it means | AWS examples |
|---|---|---|
| **Cloud** (cloud-native, all-in) | Everything runs in the cloud | An application built on Amazon S3, AWS Lambda and Amazon DynamoDB |
| **Hybrid** | Cloud resources connected to systems in your own data centre | AWS Direct Connect or AWS Site-to-Site VPN links; AWS Outposts runs AWS services in your building |
| **On-premises** (private cloud) | Everything in your own data centre, often with virtualisation | Your own servers and virtualisation software |

Why do so many companies run **hybrid** for years?

- **Migration takes time**: systems move in waves, so old and new must talk to each other.
- **Latency**: a factory system may need to stay next to the machines it controls.
- **Regulation or contracts**: some data may have to stay in a particular place.
- **Existing investments**: hardware that still has years of life.

## Worked example: one company, three models

A logistics company:

1. Runs its new tracking API on **AWS Lambda** and **Amazon DynamoDB**: a cloud-native, mostly PaaS and serverless design.
2. Keeps its warehouse control system in its own building, linked to AWS over **AWS Direct Connect**: a hybrid deployment.
3. Gives its call-centre staff **Amazon Connect**: SaaS.

Same company, several models, each chosen for a reason.

## Try it

1. In the AWS Management Console, open **Amazon EC2** and look at the Launch instance page: notice how many choices you make (an IaaS service).
2. Open **AWS Elastic Beanstalk** and look at the Create application page: notice that you mainly choose a platform and upload code (PaaS).
3. Don't launch anything; close both pages. Nothing to clean up.

## Exam tips

- "Full control of the operating system" points to **IaaS** (Amazon EC2).
- "Just upload code, AWS handles capacity and patching" points to **PaaS**, such as AWS Elastic Beanstalk; "run code without servers" points to **AWS Lambda**.
- A complete application used through a browser is **SaaS**.
- Connecting a data centre to AWS is **hybrid**; AWS Outposts brings AWS infrastructure into your own data centre.
- In every model you remain responsible for your data and access.

## Key terms

- **IaaS**: rented infrastructure; you manage the operating system and up.
- **PaaS**: a managed platform; you bring code or data.
- **SaaS**: a finished application delivered as a service.
- **Serverless**: you run code or use services without managing any servers.
- **Hybrid deployment**: cloud and on-premises systems connected and working together.
