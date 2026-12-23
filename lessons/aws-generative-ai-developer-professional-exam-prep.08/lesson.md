# Deploying models on Amazon SageMaker AI: endpoints, containers and GPUs

Your team has fine-tuned an open-weight model outside Amazon Bedrock, or found a specialist model that Bedrock doesn't offer. Legal also wants the serving stack inside your own VPC, on instances you choose. Bedrock can't host this model as it is, so you deploy it on **Amazon SageMaker AI**. The questions then change: which endpoint type, which container, which GPU instance, and how do you fit a large model into memory?

## Bedrock or SageMaker AI?

| | Amazon Bedrock | Amazon SageMaker AI |
|---|---|---|
| What you manage | Nothing: serverless API | Instances, containers, scaling |
| Models | The Bedrock catalog, imported and customized models | Almost any model, including your own containers |
| Billing | Per token (or provisioned capacity) | Per instance hour while the endpoint runs |
| Best when | A catalog model does the job | You need a model or serving stack Bedrock can't provide |

Choose SageMaker AI when the model isn't on Bedrock and can't be imported with Custom Model Import, when you need full control of the serving stack (container, framework version, inference code), or when you need a custom container. Otherwise Bedrock is usually less operational work.

## Endpoint types

- **Real-time endpoints**: instances that stay running and answer requests with low latency. This is the usual choice for interactive LLM traffic, and responses can be streamed with `InvokeEndpointWithResponseStream`. You pay while the instances run.
- **Serverless inference**: scales to zero and bills per request, but runs without GPUs and with limited memory, so it suits only small models.
- **Asynchronous inference**: requests go into an internal queue, payloads and results live in Amazon S3, and processing can run much longer than a real-time request. It can scale to zero instances when the queue is empty. Use it for long generations, large documents or bursts that can wait.
- **Batch transform**: an offline job over a whole dataset in S3, with no endpoint left running.

Check the current documentation for payload sizes and timeouts of each type.

## Why LLMs are different

A classic ML model fits in a few hundred megabytes and runs on a CPU. An LLM does not:

- **Weights need memory.** A rough rule: parameters times bytes per parameter. A 7-billion-parameter model in 16-bit precision needs about 14 GB for the weights alone.
- **The KV cache needs memory too.** While generating, the model stores attention keys and values for every token in context. It grows with context length and with the number of concurrent requests, so a model that loads fine can still run out of memory under load.
- **GPU instances** (for example the ml.g5, ml.g6 or ml.p5 families) provide that memory and the speed. Check current instance types and quotas; GPU quotas often start low.
- **Throughput is measured in tokens**, not requests: tokens per second per user, and total tokens per second per instance.
- **Cold loading is slow.** Downloading and loading tens of gigabytes of weights can take minutes, so scaling out is not instant. Keep a minimum number of instances for steady traffic.

## Containers: Large Model Inference

SageMaker AI provides **Large Model Inference (LMI) containers** built for LLM serving. You choose a backend such as **vLLM** or **TensorRT-LLM** and set options in configuration instead of writing serving code. Key techniques:

- **Tensor parallelism** splits each layer across several GPUs on one instance, so a model larger than one GPU's memory can still be served.
- **Continuous batching** groups requests from many users to keep the GPUs busy.
- **Quantization** (for example 8-bit or 4-bit weights) shrinks the model to fit a smaller, cheaper instance, at the cost of a little quality. Test it with your evaluation set.

## Inference components

An endpoint normally serves one model. With **inference components** you deploy several models onto one endpoint. Each model component declares the accelerators and memory it needs and has its own copy count and scaling policy. A busy model scales up while a quiet one stays small, and you pay for one shared fleet instead of many half-empty endpoints. Fine-tuned LoRA adapters can be deployed as inference components too: an adapter component sits on its base model's component and uses that component's compute, so many adapters share one base model's instances.

## SageMaker JumpStart and hybrid designs

**Amazon SageMaker JumpStart** is a hub of popular open-weight models with deployment settings already chosen. You can deploy from SageMaker Studio in a few clicks or with the SageMaker Python SDK.

Many applications are **hybrid**: an AWS Lambda function sends general questions to a Bedrock model and specialist requests to a SageMaker AI endpoint, behind one API.

## Worked example

Deploy a JumpStart model to a real-time endpoint, then call it from any application with boto3:

```python
from sagemaker.jumpstart.model import JumpStartModel

model = JumpStartModel(model_id="<jumpstart-model-id>")
predictor = model.deploy(accept_eula=True)
print(predictor.endpoint_name)
```

```python
import json
import boto3

runtime = boto3.client("sagemaker-runtime", region_name="us-east-1")
body = {"inputs": "Summarise our refund policy in one sentence.", "parameters": {"max_new_tokens": 100, "temperature": 0.2}}
response = runtime.invoke_endpoint(EndpointName="<endpoint-name>", ContentType="application/json", Body=json.dumps(body))
print(json.loads(response["Body"].read()))
```

The payload format, here `inputs` and `parameters`, is set by the container, not by SageMaker AI itself, so check the model's documentation. The endpoint bills per instance hour until you delete it, so delete the endpoint, endpoint configuration and model when you finish testing.

## Try it

This is a reading exercise, because GPU endpoints cost money every hour.

1. Open **Amazon SageMaker AI** in the console and open **JumpStart** (inside SageMaker Studio; labels may differ).
2. Pick a popular open-weight text model and read its card: the default instance type, license and example payload.
3. Open **Service Quotas**, choose Amazon SageMaker and search for the GPU instance type's endpoint usage quota.
4. Clean up: nothing was deployed, so there is nothing to delete.

## Exam tips

- "Model not available in Bedrock" or "full control of the container" points to **SageMaker AI**; "least operational effort" with a catalog model points to **Bedrock**.
- Long-running requests, large payloads or queued bursts point to **asynchronous inference**, not real-time.
- Serverless inference has no GPUs, so it is wrong for large LLMs.
- Several models sharing one endpoint, each scaled separately, or many LoRA adapters on one base model, points to **inference components**.
- Out-of-memory errors under load point to the **KV cache**: use a larger GPU, tensor parallelism, quantization or fewer concurrent requests.

## Key terms

- **Real-time endpoint**: always-on instances for low-latency requests.
- **Asynchronous inference**: queued requests with payloads in Amazon S3.
- **KV cache**: per-token attention data kept in GPU memory during generation.
- **LMI container**: a SageMaker AI container for serving LLMs with vLLM or TensorRT-LLM.
- **Tensor parallelism**: splitting a model across several GPUs.
- **Inference component**: one model deployed on a shared endpoint with its own scaling; an adapter component uses its base model component's compute.
