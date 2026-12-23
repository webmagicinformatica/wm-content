# AWS Certified Developer - Associate (DVA-C03): exam guide

Source: AWS, "AWS Certified Developer - Associate Exam Guide (DVA-C03)"
(docs.aws.amazon.com/aws-certification/latest/developer-associate-03/, PDF edition read 23 Dec 2026), and the
certification page aws.amazon.com/certification/certified-developer-associate (read 23 Dec 2026). Registration for
DVA-C03 opened on 27 Oct 2026; the last day to take DVA-C02 was 30 Nov 2026; DVA-C03 is the exam from 1 Dec 2026.
The domain names, weights, tasks, skills and service lists below are transcribed from the guide. The exam facts come
from the guide and the certification page and change, so lessons must tell learners to check them there.

**Exam facts (23 Dec 2026):** Associate level. 65 questions: 50 scored and 15 unscored (not identified). Question
types: multiple choice (one correct of four) and multiple response (two or more correct of five or more; all must be
chosen to score). 130 minutes. Scaled score 100 to 1,000, pass mark **720**; compensatory scoring (no per-domain pass);
unanswered questions are wrong and there is no penalty for guessing. US$150 (see AWS's exam pricing page for local
currency). Pearson VUE test centre or online proctored. English, Japanese, Korean, Portuguese (Brazil), Simplified
Chinese and Spanish (Latin America). Valid for 3 years; recertify by passing the latest version, or by earning AWS
Certified DevOps Engineer - Professional. The exam uses official short service names (Amazon SNS, not Amazon Simple
Notification Service); the in-exam Help lists them.

**Who it is for:** individuals in a developer role; 1 or more years of hands-on experience developing and maintaining
applications by using AWS services. The exam validates proficiency in developing, testing, deploying and debugging
AWS Cloud-based applications, **including using AI-assisted development tools**, and the ability to: develop and
optimize applications on AWS; use AI tools to develop applications; package and deploy applications by using CI/CD
workflows; secure application code and data; identify and resolve application issues.

**Recommended general IT knowledge:** proficiency in at least one high-level programming language; application
lifecycle management; basic cloud-focused application development; application development tools, including AI
tools; familiarity with AI-assisted development workflows.

**Recommended AWS knowledge:** develop and secure applications by using AWS service APIs, the AWS CLI and SDKs; use a
CI/CD pipeline to deploy applications on AWS; use AI tools and services to support development, testing and release
of high-quality code; integrate managed AI services into applications.

**Out of scope for the candidate:** design architectures (distributed systems, microservices, database schemas and
modeling); design and create CI/CD pipelines; administer IAM users and groups; administer servers and operating
systems; select foundation models, engineer AI prompts and design RAG architectures; design AI safety frameworks,
implement guardrails and implement AI governance; design and create ETL pipelines; design AWS networking
infrastructure.

## Domains and weights

| Tag | Domain | Weight |
|---|---|---|
| D1 | Development with AWS Services | 30% |
| D2 | Security | 26% |
| D3 | Testing and Deployment | 22% |
| D4 | Troubleshooting and Optimization | 22% |

DVA-C02 weights were 32 / 26 / 24 / 18 (Domain 3 was "Deployment").

## Domain 1: Development with AWS Services (30%)

### Task 1.1: Develop code for applications that are hosted on AWS.
- 1.1.1 Identify tightly coupled and loosely coupled systems, and use AWS services to decouple system components.
- 1.1.2 Choose between synchronous and asynchronous patterns (for example, Amazon API Gateway synchronous invocation,
  Amazon SQS based asynchronous processing, Amazon EventBridge event-driven workflows).
- 1.1.3 Create and maintain fault-tolerant and resilient applications (for example, by configuring retry with
  backoff, graceful degradation).
- 1.1.4 Create, extend, and maintain APIs (for example, configure response/request transformations, by enforcing
  validation rules).
- 1.1.5 Develop code that interacts with AWS services by using APIs and AWS SDKs.
- 1.1.6 Manage streaming data by using AWS services.
- 1.1.7 Serialize and deserialize data to integrate application code with AWS services.
- 1.1.8 Implement event-driven patterns (for example, by using EventBridge, Amazon S3 Event Notifications, Amazon SQS,
  Amazon SNS).
- 1.1.9 Use AI-assisted development tools to generate, review, and optimize code (for example, spec-driven code
  generation, automated code reviews, intelligent code completion, refactoring suggestions, security scanning).
- 1.1.10 Integrate managed AWS AI services into applications.

### Task 1.2: Develop code for AWS Lambda.
- 1.2.1 Grant Lambda functions access to private resources in VPCs.
- 1.2.2 Configure Lambda functions by defining environment variables and parameters (for example, memory,
  concurrency, timeout, runtime, handler, layers, extensions).
- 1.2.3 Handle event lifecycles and errors (for example, by using Lambda destinations, dead-letter queues).
- 1.2.4 Integrate Lambda functions with AWS services by using code, event source mappings, and destinations (for
  example, API Gateway, Amazon DynamoDB).

### Task 1.3: Use data stores during application development.
- 1.3.1 Manage data lifecycles (for example, by using Amazon S3 Lifecycle policies, TTL, retention periods).
- 1.3.2 Choose AWS data stores (for example, Amazon ElastiCache, DynamoDB, Amazon S3, Amazon RDS) based on access
  patterns.
- 1.3.3 Determine the appropriate caching solution based on data store selection.
- 1.3.4 Configure DynamoDB to support applications (for example, by selecting high-cardinality partition keys,
  applying read consistency models, performing query and scan operations, by defining keys, attributes, and indexes).

## Domain 2: Security (26%)

### Task 2.1: Implement authentication and authorization mechanisms for applications and AWS services.
- 2.1.1 Implement identity federation.
- 2.1.2 Implement access control (for example, fine-grained permissions, security tokens, MFA).
- 2.1.3 Configure programmatic access to AWS.
- 2.1.4 Use presigned URLs to provide secure, time-limited access (for example, by using Amazon S3 and Amazon
  CloudFront).
- 2.1.5 Make authenticated calls to AWS services.
- 2.1.6 Define permissions for IAM principals (for example, users, roles, services) and resources.
- 2.1.7 Assume an IAM role.

### Task 2.2: Implement encryption and manage sensitive data by using AWS services.
- 2.2.1 Apply encryption at rest and in transit.
- 2.2.2 Manage certificates by using AWS services (for example, AWS Certificate Manager, AWS Private CA).
- 2.2.3 Select and apply client-side or server-side encryption.
- 2.2.4 Use encryption keys to encrypt and decrypt data.
- 2.2.5 Generate certificates and SSH keys for development purposes.
- 2.2.6 Identify, mask, and limit access to sensitive data (for example, PII, PHI) by using AWS services.
- 2.2.7 Use secret management services to secure sensitive data.

### Task 2.3: Identify and mitigate security risks associated with using and integrating AI services into application development.
- 2.3.1 Request and manage access to AI services.
- 2.3.2 Use data privacy controls to transmit data to AI services (for example, by using VPC endpoints to establish
  private connectivity, ensuring that inputs and outputs are not used to train AI models).
- 2.3.3 Filter and control AI model inputs and outputs (for example, by applying content filtering, sensitive
  information detection, PII/PHI redaction, denied topic policies, prompt injection and manipulation protection).
- 2.3.4 Secure AI agent interactions (for example, by using tool-use authorization, session isolation,
  human-in-the-loop approval flows for sensitive actions).
- 2.3.5 Protect sensitive content in monitoring logs during interactions with AI services.

## Domain 3: Testing and Deployment (22%)

### Task 3.1: Prepare application artifacts to be deployed to AWS.
- 3.1.1 Manage dependencies for code modules (for example, environment variables, configuration files, container
  images) within packages.
- 3.1.2 Build and manage container images for deployment (for example, by using Amazon ECR, Docker files, container
  image tagging, lifecycle policies).
- 3.1.3 Use code repositories in deployment environments.
- 3.1.4 Manage environment-specific application configuration by using AWS services (for example, AWS AppConfig, AWS
  Systems Manager Parameter Store, AWS Secrets Manager, Amazon API Gateway, AWS Lambda).
- 3.1.5 Use API Gateway features and resources (for example, stage-specific URLs, endpoints).

### Task 3.2: Implement and automate application testing in AWS environments.
- 3.2.1 Develop and validate tests (for example, by using AWS SAM, AWS CDK, AWS CloudFormation).
- 3.2.2 Use mock APIs for external dependencies by using AWS services and tools (for example, API Gateway).
- 3.2.3 Create application test events (for example, by using JSON payloads to test Lambda functions and API Gateway
  APIs).
- 3.2.4 Create and configure application environments (for example, Lambda aliases, container image tags, AWS Amplify
  branches, AWS Copilot environments, API Gateway APIs).
- 3.2.5 Use AWS AI tools to generate tests and automate repetitive testing workflows (for example, automated test
  execution, test result analysis, regression testing automation, test coverage).

### Task 3.3: Deploy code by using AWS continuous integration and continuous delivery (CI/CD) services.
- 3.3.1 Use Lambda deployment packaging methods to optimize deployment efficiency (for example, .zip files, container
  images, layers).
- 3.3.2 Deploy containerized applications by using AWS container orchestration services (for example, Amazon ECS task
  definitions, Amazon EKS manifests, AWS Fargate launch types, rolling updates).
- 3.3.3 Use infrastructure as code (IaC) templates (for example, CloudFormation templates, AWS SAM templates).
- 3.3.4 Deploy application revisions to target environments by using AWS CodeDeploy.
- 3.3.5 Use AWS CodePipeline to orchestrate CI/CD pipelines (for example, invoke pipelines from linked code
  repositories, orchestrate progression through multiple environments).
- 3.3.6 Implement deployment strategies for application releases (for example, blue/green, canary, rolling).
- 3.3.7 Implement automatic or manual rollback by using AWS services (for example, CloudFormation, CodeDeploy).
- 3.3.8 Use source control features to manage application versions and releases (for example, labels, branches).
- 3.3.9 Use AWS AI tools to support CI/CD workflows (for example, automated deployment approvals, environment
  provisioning, post-deployment validation).

## Domain 4: Troubleshooting and Optimization (22%)

### Task 4.1: Assist in a root cause analysis.
- 4.1.1 Debug application code and service integration issues to identify defects.
- 4.1.2 Interpret application metrics, logs, and traces.
- 4.1.3 Query logs to find relevant data.
- 4.1.4 Troubleshoot deployment failures by using output logs.
- 4.1.5 Use AWS AI tools to analyze errors and to generate troubleshooting suggestions.

### Task 4.2: Apply logging, monitoring, and observability best practices.
- 4.2.1 Implement effective logging strategies to record application behavior and state (for example, by using
  structured logging for application events and user actions).
- 4.2.2 Implement code that emits custom metrics.
- 4.2.3 Implement notification alerts for specific actions (for example, quota limits, deployment completions).
- 4.2.4 Implement tracing by using AWS services and tools.
- 4.2.5 Monitor workload health (for example, by using application health checks, liveness and readiness probes).

### Task 4.3: Optimize applications by using AWS services and features.
- 4.3.1 Apply concurrency concepts (for example, AWS Lambda provisioned concurrency, Amazon EC2 Auto Scaling, thread
  pool management, connection pooling).
- 4.3.2 Optimize memory and compute power for an application.
- 4.3.3 Optimize application messaging (for example, by using Amazon SQS queues, Amazon SNS fan-out patterns).
- 4.3.4 Implement caching by using AWS services (for example, Amazon ElastiCache, Amazon DynamoDB Accelerator [DAX],
  Amazon CloudFront).
- 4.3.5 Detect performance bottlenecks by using AWS services (for example, Amazon CloudWatch).
- 4.3.6 Use AWS AI tools to identify optimization opportunities (for example, performance bottleneck detection,
  resource usage optimization, code efficiency improvement).

## Technologies and concepts
Analytics; application integration; compute; containers; database; developer tools; ML and AI; management and
governance; networking and content delivery; security, identity, and compliance; storage.

## In-scope AWS services
- Analytics: Amazon Athena, Amazon Data Firehose, Amazon Kinesis, Amazon OpenSearch Service
- Application Integration: Amazon EventBridge, Amazon SNS, Amazon SQS, AWS Step Functions
- Compute: Amazon EC2, AWS Elastic Beanstalk, AWS Lambda
- Containers: Amazon ECR, Amazon ECS, Amazon EKS
- Database: Amazon Aurora, Amazon DynamoDB, Amazon ElastiCache, Amazon RDS
- Developer Tools: AWS Amplify, AWS CloudShell, AWS CodeArtifact, AWS CodeBuild, AWS CodeDeploy, AWS CodePipeline,
  AWS X-Ray
- Machine Learning and AI: Amazon Bedrock, Amazon Bedrock AgentCore, Amazon Quick, Kiro
- Management and Governance: AWS AppConfig, AWS CDK, AWS CloudFormation, AWS CloudTrail, Amazon CloudWatch, Amazon
  CloudWatch Logs, AWS CLI, AWS SAM, AWS Systems Manager
- Networking and Content Delivery: Amazon API Gateway, Amazon CloudFront, Elastic Load Balancing (ELB), AWS
  PrivateLink, Amazon Route 53, Amazon VPC
- Security, Identity, and Compliance: AWS Certificate Manager (ACM), Amazon Cognito, AWS IAM, AWS KMS, AWS Private CA,
  AWS Secrets Manager, AWS STS, AWS WAF
- Storage: Amazon EBS, Amazon EFS, Amazon S3, Amazon S3 Glacier

## Out-of-scope AWS services
Amazon Quick Sight; Amazon Connect; Amazon WorkMail; Amazon AppStream 2.0; Amazon WorkSpaces; Amazon GameLift; Amazon
Polly; Amazon Rekognition; Amazon SageMaker AI; Strands Agents; AWS Managed Services (AMS); Amazon Elastic Transcoder;
AWS Application Discovery Service; AWS Application Migration Service; AWS Transfer Family; AWS Shield Advanced; AWS
Shield Standard; AWS Snow Family; AWS Storage Gateway.

## What changed from DVA-C02
- New Task 2.3 (five skills on the security of AI service use), and new skills: AI-assisted development tools and
  managed AI services (1.1.9, 1.1.10), presigned URLs (2.1.4), container images (3.1.2), AI tools for testing (3.2.5),
  container orchestration deployments (3.3.2), AI tools for CI/CD (3.3.9), AI tools for troubleshooting (4.1.5) and for
  optimization (4.3.6).
- Moved: unit testing with AWS SAM (1.1 to 3.2); Lambda performance tuning (1.2 to 4.3); serialization (1.3 to 1.1);
  API Gateway stages and custom domains (3.4 to 3.1); IaC templates stay in 3.3.
- Consolidated: four DynamoDB skills into one (1.3.4); encryption and sensitive data into Task 2.2; testing into Task
  3.2; observability and optimization skills merged in Domain 4.

## Current-state notes for writers (checked 23 Dec 2026)
- Amazon Q Developer IDE plugins and paid subscriptions reach end of support on 30 Apr 2027 (new sign-ups stopped
  15 May 2026); AWS points to **Kiro** (agentic IDE and CLI with specs, steering and hooks). The guide lists Kiro, not
  Amazon Q Developer.
- AWS X-Ray SDKs and daemon are in maintenance mode since 25 Feb 2026, end of support 25 Feb 2027; AWS recommends
  OpenTelemetry (AWS Distro for OpenTelemetry, the CloudWatch agent or the OpenTelemetry Collector). X-Ray the service
  keeps working and still receives traces.
- AWS Copilot CLI reached end of support on 12 Jun 2026 (the guide still names "AWS Copilot environments"); AWS points
  to Amazon ECS Express Mode.
- AWS CodeCommit returned to general availability for new customers on 24 Nov 2025.
- Amazon API Gateway REST APIs support response streaming (Nov 2025).
- Lambda managed runtimes change often (Node.js 24 and Python 3.14 are current): say "a supported runtime" and point
  to the Lambda runtimes page rather than promising versions.
