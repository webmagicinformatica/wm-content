# Lab: Deploy the API to the cloud and tear it down

**Goal.** Run the Copilot API from the image you built, in a real cloud, over HTTPS, with a hosted model whose key comes from the cloud's secrets store. You choose one path: **AWS** with Amazon ECS Express Mode, or **Google Cloud** with Cloud Run. You set a budget alert first, push the image, store two secrets, deploy with a scaling limit, call the public URL with and without your API key, read the logs, note the start-up time, and then delete everything.

**Where and cost.** Your own AWS or Google Cloud account, plus your `ai-builder-lab` Codespace to push the image. **This lab creates billable resources.** On AWS, Express Mode itself has no extra charge, but the Fargate task, the Application Load Balancer, CloudWatch logs and Secrets Manager secrets are billed while they exist. On Google Cloud, Cloud Run, Artifact Registry storage and Secret Manager are billed beyond their free tiers. Your hosted model provider bills the tokens you use. As a rough guide, one small Fargate task plus a load balancer for an hour costs well under US$1, and a secret in Secrets Manager costs US$0.40 per month, charged for the part of the month it exists; check each current pricing page. Each question makes several model calls (one embedding, one yes-or-no reranking call per candidate passage and the answer, so roughly 8 to 15 calls), so keep the test to a handful of questions. Keep the test short (an hour or less), and do the clean-up section the same day. Time: about 45 minutes.

**Before you start.**

- Continue in your `ai-builder-lab` Codespace from the previous lab: `docker start ollama`, `cd /workspaces/ai-builder-lab`, `uv sync`. You need the image from the Docker lab (`docker images copilot`).
- You need an API key from a hosted model provider with an **OpenAI-compatible** chat completions and embeddings endpoint (several providers and cloud AI platforms offer one; check your provider's documentation for its base URL and model ids). The cloud can't reach the Ollama in your Codespace, so this is the one lab that uses a hosted model.
- Never paste a key into a file that Git tracks, into the chat, or into a screenshot.

## 1. Point a cloud image at the hosted model

Your help-centre index stores vectors made by `nomic-embed-text`. In the cloud the API embeds each question with the provider's embedding model, so the index must be built with that same model. You build a cloud copy of the index, bake it into a separately tagged image, and then put your local index back.

1. In the Codespace terminal, load the provider settings into this shell only (not into `.env`). `read -s` keeps the key off the screen and out of your shell history:

```bash
read -s -p "Provider API key: " LLM_API_KEY; echo
export LLM_API_KEY
export LLM_BASE_URL="https://provider.example.com/v1"   # your provider's OpenAI-compatible base URL
export LLM_MODEL="provider-small-chat-model"           # a chat model id from your provider
export LLM_FALLBACK_MODEL="$LLM_MODEL"
export EMBED_MODEL="provider-embedding-model"          # an embedding model id from your provider
```

Replace the three example values with the real ones from your provider's documentation.

2. Check that the key and model work with one small request:

```bash
curl -s "$LLM_BASE_URL/chat/completions" -H "Authorization: Bearer $LLM_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"model\": \"$LLM_MODEL\", \"max_tokens\": 20, \"messages\": [{\"role\": \"user\", \"content\": \"Say hello\"}]}"
```

You should see JSON with `choices` and `usage`. A `401` means the key is wrong; a `404` usually means the base URL or model id is wrong.

3. Keep your local index safe, rebuild the index with the provider's embedding model, and build the cloud image. Use the same index command you used in the RAG lab:

```bash
cp index.db index.local.db
uv run python -m copilot.rag.index
docker build -t copilot:cloud .
mv index.local.db index.db
```

The index build prints how many chunks it embedded. The image tagged `copilot:cloud` now holds the cloud index; your Codespace is back to the local one.

4. Make a new API key for the cloud API (don't reuse your local one) and keep it in the shell:

```bash
export APP_API_KEY=$(uv run python -c "import secrets; print(secrets.token_urlsafe(24))")
echo "Your cloud API key starts with ${APP_API_KEY:0:4}"
```

Now follow **either** the AWS path (2A) **or** the Google Cloud path (2B).

## 2A. AWS: Amazon ECS Express Mode

### Set a budget alert first

1. Sign in to the AWS Management Console. Open **Billing and Cost Management > Budgets > Create budget**.
2. Choose **Use a template (simplified)**, then **Monthly cost budget**.
3. **Budget name**: `ai-builder-lab`. **Enter your budgeted amount**: a small amount you are comfortable with. **Email recipients**: your email address.
4. Choose **Create budget**. AWS emails you when actual or forecast spend crosses the thresholds.

### Sign in from the Codespace

1. Install the AWS CLI version 2 in the Codespace:

```bash
cd /tmp
curl -sSo awscliv2.zip "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip"
unzip -q awscliv2.zip && sudo ./aws/install && cd /workspaces/ai-builder-lab
aws --version
```

2. Sign in with your console credentials. The Codespace has no browser, so use the remote flow: it prints a link to open in your own browser and asks you to paste back a code:

```bash
aws login --remote
```

Pick a Region where ECS Express Mode is available (for example `ap-south-1`, Mumbai; check the ECS documentation for the current Region list) and set it for this shell:

```bash
export AWS_REGION=ap-south-1
export ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo $ACCOUNT_ID
```

It prints your 12-digit account id. If `aws login` is not available, update the CLI with the same install command plus `--update`.

### Push the image to Amazon ECR

1. In the console, open **Amazon ECR > Private registry > Repositories > Create repository**. **Repository name**: `copilot-api`. Leave the other settings and choose **Create**.
2. Push the cloud image from the Codespace:

```bash
export ECR=$ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
aws ecr get-login-password | docker login --username AWS --password-stdin $ECR
export TAG=$(git rev-parse --short HEAD)-cloud
docker tag copilot:cloud $ECR/copilot-api:$TAG
docker push $ECR/copilot-api:$TAG
```

`docker login` prints `Login Succeeded`, and the push ends with a `digest: sha256:...` line. In the console, the repository now shows the image with your tag.

CLI fallback for the repository: `aws ecr create-repository --repository-name copilot-api`.

### Store the two keys in Secrets Manager

1. Open **AWS Secrets Manager > Store a new secret**.
2. **Secret type**: **Other type of secret**. Under **Key/value pairs**, choose the **Plaintext** tab, delete the example text, and paste your provider key. Choose **Next**.
3. **Secret name**: `copilot/llm-api-key`. Choose **Next**, leave rotation off, **Next**, then **Store**.
4. Repeat for your cloud API key with the name `copilot/app-api-key`. (Print it in the terminal with `echo $APP_API_KEY` just before you paste it, then clear the screen with `clear`.)
5. Open each secret and copy its **Secret ARN**.

CLI fallback, which reads the values from your shell variables:

```bash
aws secretsmanager create-secret --name copilot/llm-api-key --secret-string "$LLM_API_KEY" --query ARN --output text
aws secretsmanager create-secret --name copilot/app-api-key --secret-string "$APP_API_KEY" --query ARN --output text
```

Each command prints the secret's ARN. Keep both ARNs:

```bash
export LLM_SECRET_ARN=$(aws secretsmanager describe-secret --secret-id copilot/llm-api-key --query ARN --output text)
export APP_SECRET_ARN=$(aws secretsmanager describe-secret --secret-id copilot/app-api-key --query ARN --output text)
```

### Create the service

1. In the console, open **Amazon Elastic Container Service** and choose **Express mode** in the navigation pane.
2. Under **Let's set up your app**, choose **Browse ECR images**: **Private repository** `copilot-api`, **Select image by** **Image tag**, and your tag.
3. **Task execution role** and **Infrastructure role**: if you have never created them, choose **Create new role** in each list (the console creates `ecsTaskExecutionRole` and the infrastructure role when you choose **Create**).
4. Open **Additional configurations - optional** and set:
   - **Name**: `copilot-api`
   - **Container port**: `8000`
   - **Health check path**: `/healthz`
   - **Environment variables** (choose **Add environment variable** for each):

| Key | Value type | Value or value from |
|---|---|---|
| `LLM_BASE_URL` | Environment variable | your provider's base URL |
| `LLM_MODEL` | Environment variable | your chat model id |
| `LLM_FALLBACK_MODEL` | Environment variable | the same chat model id |
| `EMBED_MODEL` | Environment variable | your embedding model id |
| `DAILY_TOKEN_BUDGET` | Environment variable | `100000` |
| `LLM_API_KEY` | Secret | the ARN of `copilot/llm-api-key` |
| `APP_API_KEY` | Secret | the ARN of `copilot/app-api-key` |

   `DAILY_TOKEN_BUDGET` caps the tokens the whole service may use in a day. With reranking, one question uses a few thousand tokens, so `100000` allows a few dozen test questions and then refuses politely: a hard ceiling on what a leaked key could cost you.

   - **Minimum number of tasks**: `1`. **Maximum number of tasks**: `1`. This is your scaling limit: no traffic spike can start more tasks.
5. Before you choose **Create**, let the task execution role read the two secrets. If the role already exists, open **IAM > Roles > ecsTaskExecutionRole > Add permissions > Create inline policy**, choose **JSON**, paste the policy below with your two ARNs, choose **Next**, **Policy name** `read-copilot-secrets`, **Create policy**. If the console is creating the role for you, choose **Create** first, then add this policy straight away; the first task retries until it can read the secrets.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "secretsmanager:GetSecretValue",
      "Resource": [
        "arn:aws:secretsmanager:ap-south-1:111122223333:secret:copilot/llm-api-key-AbCdEf",
        "arn:aws:secretsmanager:ap-south-1:111122223333:secret:copilot/app-api-key-GhIjKl"
      ]
    }
  ]
}
```

6. Choose **Create**. The **Resources** tab shows the cluster, service, load balancer, certificate and scaling resources being created. Note the time. When the status is **Active**, note the time again: that is your deployment time. The **Application URL** looks like `https://copilot-api-1a2b3c4d.ecs.ap-south-1.on.aws/`: the service name with a generated suffix.

If the create fails with `Unable to assume the service linked role`, wait a minute and choose **Create** again. Express Mode uses your account's default VPC; if you deleted it, create a default VPC first.

CLI fallback for the same service (after the roles exist and have the inline policy):

```bash
aws ecs create-express-gateway-service \
  --service-name copilot-api \
  --execution-role-arn arn:aws:iam::$ACCOUNT_ID:role/ecsTaskExecutionRole \
  --infrastructure-role-arn arn:aws:iam::$ACCOUNT_ID:role/ecsInfrastructureRoleForExpressServices \
  --primary-container "{\"image\":\"$ECR/copilot-api:$TAG\",\"containerPort\":8000,
    \"environment\":[{\"name\":\"LLM_BASE_URL\",\"value\":\"$LLM_BASE_URL\"},{\"name\":\"LLM_MODEL\",\"value\":\"$LLM_MODEL\"},
      {\"name\":\"LLM_FALLBACK_MODEL\",\"value\":\"$LLM_MODEL\"},{\"name\":\"EMBED_MODEL\",\"value\":\"$EMBED_MODEL\"},
      {\"name\":\"DAILY_TOKEN_BUDGET\",\"value\":\"100000\"}],
    \"secrets\":[{\"name\":\"LLM_API_KEY\",\"valueFrom\":\"$LLM_SECRET_ARN\"},{\"name\":\"APP_API_KEY\",\"valueFrom\":\"$APP_SECRET_ARN\"}]}" \
  --health-check-path "/healthz" \
  --scaling-target '{"minTaskCount":1,"maxTaskCount":1}' \
  --monitor-resources
```

The role names in this command are the ones the CLI guide creates; if the console created yours, copy the exact role ARNs from **IAM > Roles**.

### Call it and read the logs

1. Set the URL from the console and call the API:

```bash
export URL=https://copilot-api-1a2b3c4d.ecs.ap-south-1.on.aws   # your Application URL, no trailing slash
curl -s $URL/healthz
curl -s -o /dev/null -w "%{http_code}\n" -X POST $URL/ask -H "Content-Type: application/json" -d '{"question": "How long does delivery take?"}'
time curl -s -X POST $URL/ask -H "X-API-Key: $APP_API_KEY" -H "Content-Type: application/json" -d '{"question": "How long does delivery take?"}'
curl -N "$URL/ask/stream?q=Can+I+return+damaged+boots" -H "X-API-Key: $APP_API_KEY"
```

You get `{"status":"ok"}`, then `401`, then a JSON answer with citations (note the `real` time), then a stream of events ending with `event: done`. Run the timed call twice and note both times.

2. Read the logs: in the console, open **Clusters > default > Services > copilot-api > Logs**. You see uvicorn's start-up lines and one line per request with its `request_id` and status, including the `401`. The key values never appear.

Go to the **Clean up** section when you have your numbers.

## 2B. Google Cloud: Cloud Run

### Set a budget alert first

1. In the Google Cloud console, select (or create) a project for this lab, for example `ai-builder-lab-12345`.
2. Open **Billing > Budgets & alerts > Create budget**. **Name**: `ai-builder-lab`. **Projects**: your lab project. Choose **Next**.
3. **Budget type**: **Specified amount**; enter a small amount. Choose **Next**, keep the default alert thresholds, tick **Email alerts to billing admins and users**, and choose **Finish**.

### Sign in from the Codespace

1. Install the Google Cloud CLI in your home folder and sign in. The sign-in prints a link to open in your own browser and asks you to paste back a code:

```bash
curl -sSL https://sdk.cloud.google.com | bash -s -- --disable-prompts --install-dir=$HOME
source $HOME/google-cloud-sdk/path.bash.inc
gcloud auth login --no-launch-browser
gcloud config set project ai-builder-lab-12345
export REGION=asia-south1
gcloud services enable run.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
```

Use your own project id. Enabling the services takes a minute and prints `Operation ... finished successfully`.

### Push the image to Artifact Registry

```bash
gcloud artifacts repositories create copilot --repository-format=docker --location=$REGION
gcloud auth configure-docker $REGION-docker.pkg.dev --quiet
export IMAGE=$REGION-docker.pkg.dev/$(gcloud config get-value project)/copilot/copilot-api:$(git rev-parse --short HEAD)-cloud
docker tag copilot:cloud $IMAGE
docker push $IMAGE
```

The push ends with a `digest: sha256:...` line. In the console, **Artifact Registry > Repositories > copilot** shows the image.

### Store the two keys in Secret Manager

```bash
printf '%s' "$LLM_API_KEY" | gcloud secrets create llm-api-key --data-file=-
printf '%s' "$APP_API_KEY" | gcloud secrets create app-api-key --data-file=-
export SA=$(gcloud projects describe $(gcloud config get-value project) --format='value(projectNumber)')-compute@developer.gserviceaccount.com
for s in llm-api-key app-api-key; do
  gcloud secrets add-iam-policy-binding $s --member=serviceAccount:$SA --role=roles/secretmanager.secretAccessor
done
```

The service will run as the project's default compute service account, which now may read exactly these two secrets. In the console you can check under **Security > Secret Manager**.

### Deploy with a scaling limit

```bash
gcloud run deploy copilot-api \
  --image $IMAGE \
  --region $REGION \
  --port 8000 \
  --min-instances 0 \
  --max-instances 1 \
  --set-env-vars "LLM_BASE_URL=$LLM_BASE_URL,LLM_MODEL=$LLM_MODEL,LLM_FALLBACK_MODEL=$LLM_MODEL,EMBED_MODEL=$EMBED_MODEL,DAILY_TOKEN_BUDGET=100000" \
  --set-secrets "LLM_API_KEY=llm-api-key:latest,APP_API_KEY=app-api-key:latest" \
  --allow-unauthenticated
```

`--max-instances 1` is your scaling limit. `--allow-unauthenticated` makes the URL reachable from the internet; your `X-API-Key` check still protects every route except the health checks. The command ends with `Service URL: https://copilot-api-...run.app`. If your organisation's policy blocks public services, the deploy says so; deploy without that flag and call the URL with `-H "Authorization: Bearer $(gcloud auth print-identity-token)"` added to each curl.

Console alternative: **Cloud Run > Deploy container > Service**, choose the image from Artifact Registry, **Region** `asia-south1`, **Authentication** **Allow unauthenticated invocations**, and under **Containers, Volumes, Networking, Security**: **Container port** `8000`, the five variables under **Variables & Secrets**, the two secrets with **Reference a secret** as environment variables, and **Maximum number of instances** `1` under **Revision scaling**.

### Call it, read the logs, measure the cold start

1. Call the API:

```bash
export URL=$(gcloud run services describe copilot-api --region $REGION --format='value(status.url)')
curl -s $URL/healthz
curl -s -o /dev/null -w "%{http_code}\n" -X POST $URL/ask -H "Content-Type: application/json" -d '{"question": "How long does delivery take?"}'
time curl -s -X POST $URL/ask -H "X-API-Key: $APP_API_KEY" -H "Content-Type: application/json" -d '{"question": "How long does delivery take?"}'
curl -N "$URL/ask/stream?q=Can+I+return+damaged+boots" -H "X-API-Key: $APP_API_KEY"
```

You get `{"status":"ok"}`, then `401`, then a JSON answer with citations, then a stream ending with `event: done`.

2. Measure a cold start: with `--min-instances 0`, Cloud Run stops the instance after a period with no requests. Wait about 15 minutes without calling the service, then run the timed `/ask` call twice. The first `real` time includes starting a new instance; the second doesn't. The difference is your cold-start cost.

3. Read the logs: **Cloud Run > copilot-api > Logs**, or `gcloud run services logs read copilot-api --region $REGION --limit 20`. You see the start-up lines and one line per request with its `request_id`, including the `401`.

## 3. Record your numbers

Add a short section to `README.md` (no keys, no URLs you want to keep private):

```markdown
## Cloud test (date)
- Platform: ECS Express Mode or Cloud Run, Region:
- Deployment time (create to active):
- First /ask after idle (s):        Second /ask (s):
- Without X-API-Key: 401 (yes/no)
- Everything deleted on (date and time):
```

Commit it later with the clean-up confirmed.

## Check your work

- `curl` to the public HTTPS URL with your `X-API-Key` returned an answer from the hosted model, whose key came from Secrets Manager or Secret Manager.
- The same request without the key returned `401`.
- After the clean-up below, the console shows no service, image repository or secret left for this lab.

## Clean up

Do this the same day. Deleting the service stops the main charges; the other resources are cheap but still billed.

**AWS:**

1. **ECS > Clusters > default > Services**, select `copilot-api`, **Delete**, type `delete`, **Delete**. Stay on the page: it lists the resources removed (service, load balancer if no other service uses it, target group, security groups, certificate, scaling policy) and any retained ones. CLI: `aws ecs delete-express-gateway-service --service-arn <service ARN from the console>`.
2. **CloudWatch > Log groups**: select the log group named after the cluster and service, **Actions > Delete log group(s)**. ECS keeps it when the service is deleted.
3. **ECR > Repositories**: select `copilot-api`, **Delete**, type `delete`. CLI: `aws ecr delete-repository --repository-name copilot-api --force`.
4. **Secrets Manager**: open each `copilot/...` secret, **Actions > Delete secret**, waiting period **7** days (the shortest in the console). CLI, without the waiting period: `aws secretsmanager delete-secret --secret-id copilot/llm-api-key --force-delete-without-recovery` and the same for `copilot/app-api-key`.
5. Optional: delete the `read-copilot-secrets` inline policy from `ecsTaskExecutionRole`. Then run `aws logout` in the Codespace.

**Google Cloud:**

```bash
gcloud run services delete copilot-api --region $REGION --quiet
gcloud artifacts repositories delete copilot --location $REGION --quiet
gcloud secrets delete llm-api-key --quiet
gcloud secrets delete app-api-key --quiet
gcloud auth revoke --all
```

Or shut down the whole lab project: **IAM & Admin > Settings > Shut down**.

**Both:** remove the cloud image from the Codespace (`docker rmi copilot:cloud` and the tagged copy), revoke the provider key in your provider's console if you made it only for this lab, and open the billing console the next day to confirm no new charges are accruing. Keep `copilot:dev`, your local index and the budget alert. Stop the Codespace when you take a break.
