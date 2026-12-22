# Where models come from and how they're served: open models, custom training and managed APIs

Your team wants to add a model to a product. Before anyone writes a prompt, someone has to answer two questions. Where does the model come from? Where will it run, and who looks after it? On AWS there are three usual sources of models and two ways to serve them. Your choice decides how much control you have, how much work you take on and how you pay.

## Three sources of models

- **Proprietary foundation models on Amazon Bedrock.** A foundation model is a large model pre-trained on broad data and adapted to many tasks. Bedrock offers Amazon's own family, Amazon Nova, and models from other providers. You call these models, but you never see their weights (the learned numbers inside the model).
- **Open-source pre-trained models.** Their weights are published, often on Hugging Face. Amazon SageMaker JumpStart lists many of them and lets you deploy or fine-tune them in your own account. Open models come with a licence, so check what it allows before you use one in a product.
- **A custom model you train.** You train a model on your own data, for example with SageMaker AI training jobs. This suits a narrow task on your own labeled data, such as fraud scores from your own transaction history.

## Two ways to serve a model in production

**Managed API service.** On AWS this is Amazon Bedrock. There are no servers for you to run. Bedrock scales for you, and with on-demand use you pay per input and output token. AWS runs the infrastructure; you look after your prompts, your data and who has access.

**Self-hosted API.** You deploy the model yourself and put your own API in front of it:

- **A SageMaker AI endpoint.** AWS manages the hosting, but you choose the instance type and the scaling settings.
- **Amazon EC2, Amazon ECS or Amazon EKS.** You also look after the servers or containers, the serving software and the scaling.

Self-hosting gives you more control and asks for more work. With a real-time endpoint or a server, you pay for the compute while it runs, even when no requests arrive.

| Option | What you look after | What you pay for | Control |
|---|---|---|---|
| Amazon Bedrock (managed API) | Prompts, data, access | Tokens (on-demand) | Least |
| SageMaker AI endpoint (self-hosted) | Model, instance type, scaling settings | Compute while it runs | More |
| EC2, ECS or EKS (self-hosted) | Servers or containers, serving software, scaling | Compute while it runs | Most |

For current prices, check the Amazon Bedrock and Amazon SageMaker AI pricing pages.

## Three doors

A simple way to remember the options is three doors:

- **Call an API:** the least effort and the least control.
- **Host it yourself:** more effort and more control.
- **Train your own:** the most effort, but the model is fully yours.

## How to choose

- **Control.** Do you need a specific model version, special hardware or a model inside your own network? That points to self-hosting.
- **Cost.** Per-token pricing suits spiky or modest traffic. Steady, heavy traffic can make dedicated compute worth comparing. Check the current pricing pages before you decide.
- **Skills.** Running endpoints, containers and clusters needs people who know how. A managed API needs very little operations work.
- **Compliance.** Your rules on data handling, Region and audit may decide the option for you.

## Where Amazon Quick and Kiro fit

Two more AWS tools often come up next to these options. Neither is a place to host your model. They are tools that use AI for you.

- **Amazon Quick** gives business users AI-powered insights, research and agents over their company's data, without writing ML code.
- **Kiro** is an AI-assisted development environment. Developers use it to build software from specs.

Both are newer products, so check their current feature lists in the official documentation.

## Worked example: one company, three needs

Picture a retail company with three needs.

1. **Support** wants short summaries of customer tickets, with no servers to look after. A managed API fits: Amazon Bedrock, paying per token.
2. **A product team** has chosen an open model and wants to fix its version and hardware. It deploys the model from SageMaker JumpStart to a SageMaker AI endpoint.
3. **The risk team** wants fraud scores from its own transaction history. That is a narrow task on its own labeled data, so a custom model trained in SageMaker AI fits.

If the company's analysts also want to ask questions of sales data in plain language, that is a job for Amazon Quick, not a hosting decision.

## Try it

You only browse in this exercise. Never click Deploy.

1. Sign in to the AWS console and set the Region to US East (N. Virginia) us-east-1.
2. Open Amazon Bedrock and go to the model catalog. Filter by provider and note Amazon Nova and at least two other providers.
3. Open one model's card and note the provider and the kinds of input and output it supports.
4. Open the Amazon SageMaker AI console and find JumpStart (the console path changes over time; check the current documentation). Open one open-source model's card and note the provider, the licence and the instance types it would need.
5. For each model you looked at, write which door it belongs to: call an API, host it yourself, or train your own.
6. Clean up: if you only browsed, nothing was created. If the console made you create a SageMaker AI domain to open JumpStart, delete its apps and spaces, then its user profiles, then the domain, so nothing keeps running or storing data (see "Delete a domain" in the SageMaker AI documentation).

## Exam tips

- "No servers to manage", "serverless" or "pay per token" points to a managed API: Amazon Bedrock.
- "Full control", "specific open-source model" or "choose the instance type" points to self-hosting, usually SageMaker JumpStart and a SageMaker AI endpoint.
- A narrow prediction from your own labeled data (fraud, churn) points to training a custom model in SageMaker AI.
- Amazon Quick is for business users and Kiro is for developers. Neither is an answer to "where should we host the model".
- The exam asks you to choose, not to build: you won't be asked to code a deployment.

## Key terms

- **Foundation model (FM):** a large model pre-trained on broad data and adapted to many tasks.
- **Proprietary model:** a model whose weights are not published; you use it through the provider's API.
- **Open-source pre-trained model:** a model whose weights are published under a licence, which you can host and adapt.
- **Managed API service:** a provider runs the model and you call it; on AWS, Amazon Bedrock.
- **Self-hosted API:** you deploy the model on compute you choose (a SageMaker AI endpoint, EC2, ECS or EKS) and serve it yourself.
- **SageMaker JumpStart:** a SageMaker AI feature that lists pre-trained and foundation models to deploy or fine-tune.
- **Weights:** the learned numbers inside a model.
