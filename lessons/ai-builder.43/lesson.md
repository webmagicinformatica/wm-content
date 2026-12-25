# Deploying containers to AWS with ECS Express Mode

You have a container image that runs your AI API. Putting it on the internet used to mean a cluster, a task definition, a load balancer, listeners, target groups, a certificate, security groups, scaling policies and log groups, each configured by hand. Amazon ECS Express Mode does most of that for you.

## What Express Mode is

**Amazon ECS Express Mode** (launched in November 2025) deploys a container image as a web service from one console screen or one CLI command. From the image, a task execution role and an infrastructure role, it sets up:

- an **Amazon ECS service** running on **AWS Fargate** (serverless containers: no servers to manage);
- an internet-facing **Application Load Balancer**, with a certificate, so the service gets an **HTTPS URL** of the form `https://<service-name>.ecs.<region>.on.aws/`;
- **auto scaling** based on CPU use, with a minimum and maximum number of tasks;
- **logs in Amazon CloudWatch**, health checks, and safe rolling updates for later deployments.

It is still ordinary ECS underneath, so you can see and adjust every resource it created.

## The steps

1. **Push the image to Amazon ECR**, the AWS container registry. Tag it with the Git commit, not only `latest`.
2. **Create two IAM roles** (the console can create them for you): a **task execution role**, which lets ECS pull the image, read secrets and write logs, and an **infrastructure role**, which lets Express Mode create the load balancer, scaling and related resources.
3. **Create the Express Mode service**: the image, the container port your app listens on (for FastAPI with uvicorn, often 8000), the health check path (for example `/healthz`), CPU and memory, and the scaling limits.
4. **Wait for the status to become Active**, then call the URL.

## Secrets

Your API needs at least two secrets: its own API key and the model provider's key. Never put them in the image or as plain environment values.

- Store them in **AWS Secrets Manager** (or Systems Manager **Parameter Store**).
- In the service's environment variables, choose the value type **Secret** and give the secret's ARN. ECS reads the value when the task starts and passes it to the container as an environment variable.
- The **task execution role** needs permission to read exactly those secrets (`secretsmanager:GetSecretValue` on their ARNs).

There is a second option for AWS models: call **Amazon Bedrock** with the service's **task role**, an IAM role your code runs as. Then there is no model key at all; access is granted and revoked through IAM.

## Health, logs and scaling limits

- **Health checks**: the load balancer calls your health path; tasks that fail are replaced. Keep `/healthz` fast and free of model calls.
- **Logs**: container output goes to a CloudWatch log group. Log the request id with every line so you can find one request.
- **Scaling limits**: auto scaling adds tasks when CPU is busy. Set a **maximum number of tasks** you can afford, so a traffic spike, a bug or an attack can't scale your bill without bound. Pair it with per-user limits in the API itself.

## Costs

Express Mode itself has no extra charge, but the resources it creates are billed: Fargate CPU and memory for every running task, the Application Load Balancer for every hour it exists, CloudWatch logs, and data transfer. The model provider bills tokens separately. Check the current pricing pages, set a **budget alert** before you start, and **delete the service** when you finish testing. Deleting an Express Mode service removes the resources it created for it, such as the load balancer if no other service uses it; the CloudWatch log group, the ECR repository and your secrets stay until you delete them.

## Worked example

```bash
# 1. Push the image (after creating the repository and logging in to ECR)
docker tag copilot-api:3f2a91c 111122223333.dkr.ecr.ap-south-1.amazonaws.com/copilot-api:3f2a91c
docker push 111122223333.dkr.ecr.ap-south-1.amazonaws.com/copilot-api:3f2a91c

# 2. Create the service with a secret, a health path and a scaling limit
aws ecs create-express-gateway-service \
  --service-name copilot-api \
  --execution-role-arn arn:aws:iam::111122223333:role/ecsTaskExecutionRole \
  --infrastructure-role-arn arn:aws:iam::111122223333:role/ecsInfrastructureRoleForExpressServices \
  --primary-container '{"image":"111122223333.dkr.ecr.ap-south-1.amazonaws.com/copilot-api:3f2a91c","containerPort":8000,"secrets":[{"name":"LLM_API_KEY","valueFrom":"arn:aws:secretsmanager:ap-south-1:111122223333:secret:copilot/llm-key"}]}' \
  --health-check-path "/healthz" \
  --scaling-target '{"minTaskCount":1,"maxTaskCount":2}' \
  --monitor-resources
```

The account id and secret ARN are placeholders. When the status is Active, the output and the console show the application URL.

## The same image elsewhere

Nothing here is AWS-specific inside the container. The same image runs on **Azure Container Apps** or **Google Cloud Run**; only the registry, the secrets store and the deploy command change.

## Try it

1. In your own AWS account, create a budget alert first (Billing and Cost Management > Budgets).
2. Push any small web image to a new ECR repository.
3. Open the ECS console, choose **Express mode**, enter the image URI, let the console create the two roles, and under **Additional configurations** set the container port and a maximum of 2 tasks.
4. When the service is active, open its URL.
5. Clean up: delete the service (Clusters > default > Services > Delete), then the ECR repository and the log group.

## Common mistakes

- No maximum task count, so scaling has no ceiling.
- A provider key typed as a plain environment value instead of a secret reference.
- Forgetting that the load balancer bills by the hour while the service exists.
- A health check path that calls the model, so a slow provider marks healthy tasks as failed.

## Key terms

- **AWS Fargate**: runs containers without servers to manage.
- **Task execution role / task role**: the role ECS uses to start the task, and the role your code runs as.
- **Application Load Balancer**: spreads HTTPS traffic across tasks.
- **Amazon ECR**: the AWS container image registry.
