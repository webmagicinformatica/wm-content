# Inference options on AWS: real-time, serverless, asynchronous and batch

A fraud check has to answer while your customer waits at checkout. A churn score for every customer only needs to be ready by tomorrow morning. Both are predictions from a trained model, but they need very different ways of serving that model. This page explains the four inference options on AWS and how to pick the right one for a workload.

## What it is and why it matters

**Inference** is the moment a trained model makes a prediction on new data. Training happens once in a while. Inference happens every time someone, or something, needs an answer. So the way you serve a model shapes both how fast it answers and what it costs to run.

Three questions decide the option:

- **Latency**: how quickly must the answer come back to whoever asked?
- **Traffic**: is it steady all day, does it come in bursts, or does it arrive only now and then?
- **Payload and processing time**: how big is each request, and how long does the model need to process it?

Your answers point to one of four options: real-time, serverless, asynchronous or batch.

## How each option works

### Real-time inference

A real-time **endpoint** is always on. One or more instances (servers) stay running, so a request gets an answer in milliseconds. This suits steady, predictable traffic where someone is waiting, like a fraud check at checkout. The cost is that you pay for those instances the whole time the endpoint exists, even when nobody is calling it.

### Serverless inference

Serverless inference removes the always-on part. AWS starts compute when requests arrive, scales to zero when they stop, and you pay for the processing you use rather than for idle time. The trade-off is a **cold start**: after a quiet period, the first request waits a little longer while capacity starts up again. Serverless fits intermittent or spiky traffic that can accept an occasional slow first response.

### Asynchronous inference

Asynchronous inference also uses an endpoint, but requests don't get an instant reply. They are placed in a **queue** and processed in turn. It is built for large payloads and long processing, such as a long audio file, with processing times of up to about an hour (check the current documentation for the exact limits). The result is written to Amazon S3, and you can be notified when it is ready. Because no caller is waiting, the endpoint can scale down when the queue is empty.

### Batch inference

Batch inference has no endpoint at all. You point a job at a whole dataset in Amazon S3. The job processes every record, writes the results back to S3, and stops. In Amazon SageMaker AI this is called **batch transform**. Amazon Bedrock offers **batch inference** for foundation models, at a lower price than on-demand calls for supported models (check the current Amazon Bedrock pricing page). Batch suits nightly or weekly jobs over large offline datasets where nobody is waiting.

| Option | Answer speed | Traffic pattern | Payload and processing | You pay for |
|---|---|---|---|---|
| Real-time | Milliseconds | Steady, interactive | Small, quick | Instances while the endpoint runs |
| Serverless | Fast, with cold starts | Intermittent or spiky | Small, quick | Processing you use |
| Asynchronous | Minutes, result later | Requests arrive over time | Large or slow, up to about an hour | Instances while processing; can scale down |
| Batch | Hours, on a schedule | A whole dataset at once | Many records | The job while it runs |

## Managed API or your own endpoint

There is one more choice to keep apart from the four options.

- **Amazon Bedrock on-demand**: you call a managed API and pay per token. There is no endpoint for you to run or size. Less to operate.
- **Your own endpoint on SageMaker AI**: you host the model yourself. You pick the model, the instances and one of the four options, and you pay for the compute you run. More control, and more work.

For big offline jobs on foundation models, Amazon Bedrock batch inference sits alongside both.

## Worked example: Asha's online shop

Asha's online shop runs four models. Each one gets a different inference option.

| Workload | What it needs | Option |
|---|---|---|
| Fraud check on the checkout page | An answer in milliseconds while the customer waits | Real-time endpoint |
| Internal HR helper | A few questions a day; no need to pay for idle compute | Serverless endpoint |
| Analysis of long call recordings | Large files, long processing; results in S3 when ready | Asynchronous endpoint |
| Churn score for the whole customer table | Ready for the marketing team every morning | Batch job every night |

Notice that the type of model didn't decide anything. The latency, the traffic and the payload did.

## Try it

1. On paper or in a spreadsheet, make four columns: Real-time, Serverless, Asynchronous, Batch.
2. Place each scenario in a column:
   - a shopping assistant that answers shoppers in milliseconds all day;
   - a document classifier that one team uses a few times a week;
   - large satellite images, each taking many minutes to analyse, uploaded through the day;
   - scoring last week's transactions every Sunday night;
   - translating a full product catalogue once a quarter.
3. Optional: sign in to the AWS console in your lab Region. Open Amazon SageMaker AI and find where endpoints and batch transform jobs are listed in the inference area of the menu. Then open Amazon Bedrock and find the batch inference page. Menu names change, so check the current documentation if you can't find them. Don't create anything: an endpoint left running costs money.
4. Check your answers: real-time, serverless, asynchronous, batch, batch.
5. Clean up: you only looked, so there is nothing to clean up.

## Exam tips

- Read for the clue words. "Milliseconds" or steady, interactive traffic points to real-time. "Intermittent", long idle periods or "tolerates cold starts" points to serverless.
- "Large payload" or "processing up to an hour" with results in S3 points to asynchronous. "Nightly", "weekly" or "the whole dataset, no one waiting" points to batch.
- Asynchronous and batch both work offline, but asynchronous handles individual requests that arrive over time, while batch handles a whole dataset at once with no endpoint.
- "Pay only when used, scales to zero" is serverless; "always on, lowest latency" is real-time.
- "No endpoint to manage, pay per token" points to Amazon Bedrock on-demand; "host your own model and choose the instances" points to SageMaker AI.

## Key terms

- **Inference**: using a trained model to make a prediction on new data.
- **Endpoint**: a hosted address that receives requests and returns the model's predictions.
- **Latency**: the time between sending a request and getting the answer.
- **Payload**: the data sent with one request, such as a text, an image or an audio file.
- **Cold start**: the extra wait on the first request after a serverless endpoint has been idle.
- **Batch transform**: SageMaker AI's name for batch inference over a dataset in S3.
- **On-demand**: calling a managed model API and paying per use, here per token, with no endpoint to run.
