# AWS Elastic Beanstalk and AWS Amplify: managed deployments, environments and branches

A small team runs a Python web app and a React front end. They don't want to manage load balancers, Auto Scaling groups or build servers; they want to push code and see it live. **AWS Elastic Beanstalk** manages the infrastructure for classic web apps, and **AWS Amplify** builds and hosts front-end and full-stack apps from a Git branch.

## Elastic Beanstalk concepts

- An **application** holds **application versions** (uploaded source bundles) and **environments**.
- An **environment** runs one version on a **platform** (Python, Node.js, Java, .NET, PHP, Ruby, Go, Docker). Beanstalk creates the EC2 instances, Auto Scaling group, load balancer and alarms for you, through CloudFormation.
- **Web server environments** serve HTTP; **worker environments** process messages from an SQS queue.
- Customise with `.ebextensions/*.config` files (resources and option settings) and `.platform/` hooks and proxy configuration in the source bundle.
- Environment variables (`eb setenv`) and settings such as instance type live with the environment, so dev and prod can run the same version with different configuration.
- The **EB CLI**: `eb init`, `eb create dev-env`, `eb deploy`, `eb setenv KEY=value`, `eb logs`.

## Deployment policies

| Policy | How it works | Capacity during deploy | Rollback |
|---|---|---|---|
| **All at once** | All instances updated together | Downtime | Redeploy |
| **Rolling** | Batches updated in turn | Reduced | Redeploy |
| **Rolling with additional batch** | Starts an extra batch first | Full | Redeploy |
| **Immutable** | New instances in a temporary Auto Scaling group | Full (double during deploy) | Fast: terminate new instances |
| **Traffic splitting** | New instances get a share of traffic for an evaluation period | Full | Fast, automatic on failed health |

For **blue/green**, create a second environment with the new version, test it, then **swap environment URLs** (a DNS change). It's the safest choice for big changes such as a new platform version.

## AWS Amplify

**Amplify Hosting** connects to a Git repository (GitHub, GitLab, Bitbucket, CodeCommit):

- each connected **branch** builds and deploys to **its own URL** (`main` for production, `dev` for testing);
- **pull request previews** create a temporary environment per pull request;
- `amplify.yml` defines the build (`preBuild`, `build`, artifacts and cache), and **environment variables** can differ per branch;
- custom domains, redirects and password protection per branch.

**Amplify Gen 2** defines backends in TypeScript: authentication with **Amazon Cognito**, data with **AWS AppSync** and DynamoDB, storage in S3 and functions in Lambda. Each developer can run a **cloud sandbox**, a personal copy of the backend, while coding.

## Which managed option?

- **Elastic Beanstalk**: a traditional web app or API on EC2 instances with little infrastructure code.
- **Amplify**: web front ends and full-stack apps with branch-based environments.
- **Lambda with SAM or CDK**, or **ECS on Fargate**: when you want finer control of serverless or container architecture.

## Worked example

The team deploys the Python API with Beanstalk: `dev-env` uses **all at once** for speed, `prod-env` uses **immutable** so a bad version never touches live instances. A big framework upgrade goes to a cloned environment, is tested, and goes live by swapping URLs. The React app is on Amplify: `main` deploys to production, `dev` to a test URL, and each pull request gets a preview link for review.

## Try it

1. In Elastic Beanstalk, create an application with the Python platform and the sample application, as a single-instance environment.
2. Open the environment URL, then change the deployment policy setting to Immutable and redeploy the sample to watch the events.
3. Clean up: terminate the environment and delete the application (and the Beanstalk S3 bucket objects if you uploaded your own versions).

## Exam tips

- Full capacity and fastest rollback on EC2: **immutable**. Some downtime acceptable, fastest: **all at once**.
- Full capacity without extra cost of doubling: **rolling with additional batch**.
- Zero-downtime major change with a quick switch back: **blue/green with swap URLs**.
- Background jobs from a queue: a Beanstalk **worker environment**.
- A separate URL per Git branch or pull request: **Amplify Hosting**.

## Key terms

- **Environment**: a running Beanstalk deployment of one version.
- **Deployment policy**: how Beanstalk replaces versions.
- **Swap URLs**: Beanstalk's blue/green switch.
- **Branch deployment**: Amplify's per-branch build and URL.
