# Inference options: in-Region, geographic and global cross-Region inference

It is Monday morning, every Ridgeway Gear customer is asking about weekend orders, and your assistant starts returning throttling errors. Meanwhile your compliance lead asks a different question: where exactly is a customer's message processed? Both questions lead to the same choice: how your request reaches a model. Bedrock gives you three options.

## In-Region inference

When you call a model by its plain model ID, for example `amazon.nova-micro-v1:0`, Bedrock processes the request in the Region you called. If you call `us-east-1`, the work happens in `us-east-1`.

This is the simplest option and the strictest for data residency. Its limit is capacity: you share that one Region's capacity for the model, so at busy times you are more likely to be throttled.

## Cross-Region inference with system-defined profiles

An **inference profile** is an ID that Bedrock can route to more than one Region. AWS defines two kinds for you.

- **Geographic profiles** start with a geography prefix such as `us.`, `eu.`, `apac.` or `jp.`. A request sent through `us.amazon.nova-2-lite-v1:0` may be processed in any of the US Regions that the profile lists, but never outside that geography.
- **Global profiles** start with `global.`. A request may be routed to any supported commercial Region in the world. This gives the most capacity.

You still send the request to your own Region's endpoint. Bedrock decides where to process it, based on available capacity.

## Why cross-Region inference matters

- **More throughput and fewer throttles at peak**, because the load spreads across several Regions.
- **Some models are offered only through profiles.** Amazon Nova 2 Lite in `us-east-1` is called as `us.amazon.nova-2-lite-v1:0` or `global.amazon.nova-2-lite-v1:0`; its plain ID is not offered there in-Region. The model card lists which IDs work in which Region.

## Data residency: the trade-off

Here is what stays where when you use a profile:

| | In-Region | Geographic profile | Global profile |
|---|---|---|---|
| Data at rest (logs, knowledge bases, stored resources) | Source Region | Source Region | Source Region |
| Where the request is processed | Source Region | Any Region in that geography | Any supported commercial Region |
| Capacity | One Region | Several Regions | The most |

The model card lists the destination Regions for each profile. Choose like this:

- Processing must stay in **one Region**: use in-Region IDs, and pick models offered in-Region.
- Processing must stay in **one geography**, such as the US or the EU: use a geographic profile.
- No residency requirement and you want the most headroom: use a global profile.

Check this with whoever owns compliance before you launch, not after.

## IAM for profiles

To call through a profile, the caller needs `bedrock:InvokeModel` (and `bedrock:InvokeModelWithResponseStream` for streaming) on two kinds of resource: the inference profile itself, and the foundation model in each destination Region the profile can route to.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": [
        "arn:aws:bedrock:us-east-1:111122223333:inference-profile/us.amazon.nova-2-lite-v1:0",
        "arn:aws:bedrock:*::foundation-model/amazon.nova-2-lite-v1:0"
      ]
    }
  ]
}
```

Replace `111122223333` with your account ID. Global profiles need a slightly different model resource; the Bedrock documentation on cross-Region inference shows the exact ARNs.

Model invocation logs and CloudTrail records stay in your source Region, even when the request was processed elsewhere. So your monitoring setup doesn't change.

## Application inference profiles

There is a third kind of profile: one you create yourself. An **application inference profile** copies a model or a system-defined profile and lets you add tags, such as `project=ridgeway`. Calls through it show up under that tag in cost reports, which is how you track what one application spends. You will create one when we look at monitoring and cost.

## Try it

1. Open AWS CloudShell in `us-east-1`.
2. List the system-defined profiles:

```bash
aws bedrock list-inference-profiles --query 'inferenceProfileSummaries[].inferenceProfileId'
```

3. Find the `us.` and `global.` IDs for Nova 2 Lite in the output.
4. Open the Nova 2 Lite model card in the console and compare: which Regions can each profile route to?

You only listed and read, so there is nothing to clean up.

## Common mistakes

- Calling Nova 2 Lite by its plain ID in `us-east-1` and getting a validation error instead of using the `us.` or `global.` profile.
- Using a global profile for a workload whose processing must stay in one geography.
- Granting `bedrock:InvokeModel` on the profile only, and forgetting the foundation model in the destination Regions.
- Assuming logs move with the request: they stay in the source Region.

## Key terms

- **In-Region inference**: processing in the Region you call, using the plain model ID.
- **Inference profile**: an ID that lets Bedrock route a request to one or more Regions.
- **Geographic profile**: a system-defined profile (`us.`, `eu.`, `apac.`, `jp.`) that stays inside one geography.
- **Global profile**: a system-defined profile (`global.`) that can use any supported commercial Region.
- **Source Region**: the Region you send the request to, where data at rest and logs stay.
- **Application inference profile**: a profile you create to tag and track one application's usage.
