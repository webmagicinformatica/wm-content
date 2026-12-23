# Edge and real-time patterns: CloudFront Functions, Lambda@Edge and WebSocket APIs

A global news site needs three things. Every request must be redirected to the right country edition in under a millisecond. Some pages must be personalised with data looked up from a service. And breaking-news alerts must reach two million open browsers within a second. Each need has a different right answer on AWS.

## CloudFront Functions

**CloudFront Functions** run lightweight JavaScript at CloudFront's edge locations, the points closest to viewers.

- Only the **viewer request** and **viewer response** events.
- Execution in **under a millisecond**, scaling to millions of requests per second, at a much lower price than Lambda@Edge.
- No network calls and no access to the request body.
- Good for **header rewrites, redirects, URL normalisation, cache-key changes and simple token checks**.
- **CloudFront KeyValueStore** gives a function a small key-value lookup, such as a redirect table, without a redeploy.

## Lambda@Edge

**Lambda@Edge** runs Node.js or Python functions at CloudFront's **regional edge caches**.

- All four events: **viewer request, viewer response, origin request and origin response**.
- Can make **network calls**, read the request body, and use larger packages; it allows seconds of run time rather than a millisecond.
- You create the function in **us-east-1** and associate a **published version** with the distribution; CloudFront replicates it worldwide.
- Good for **authentication against an external service, personalisation that needs a lookup, origin selection and image transformations** on origin responses.

## Choosing

- Simple, very high volume, header or URL work: **CloudFront Functions**.
- Needs a network call, the body, or an origin event: **Lambda@Edge**.
- Needs a database, long processing or strong consistency: let the **origin** do it, and cache the result.

## Real-time push with WebSocket APIs

HTTP APIs answer requests; they can't push. An **Amazon API Gateway WebSocket API** keeps a two-way connection open.

- **Routes**: `$connect` when a client connects, `$disconnect` when it leaves, `$default`, and custom routes chosen by a **route selection expression** such as `$request.body.action`.
- On `$connect`, a Lambda function stores the **connection ID** in an Amazon DynamoDB table, often with the user or topic.
- To push a message, the backend calls the **`@connections` API** with `POST` on the connection ID. A `410 Gone` response means the client left, so delete that ID.
- Limits to design around: an **idle timeout of 10 minutes** and a **maximum connection duration of 2 hours**, so clients send heartbeats and reconnect.
- Cost: you pay for **messages** and **connection minutes**.

## Fan-out for real time

Publish once and push to many: a producer publishes an alert to Amazon SNS or Amazon EventBridge, a function reads the matching connection IDs from DynamoDB, and pushes to each. For managed fan-out, **AWS AppSync** offers **GraphQL subscriptions** and **AppSync Events**, a publish-subscribe WebSocket service with channels, so you don't store connection IDs yourself.

## A worked example

The news site uses a CloudFront Function with KeyValueStore to redirect by country, Lambda@Edge on viewer request to add a subscriber-segment header fetched from a profile service, with the cache policy including that header in the cache key so each segment gets the right cached page, and AppSync Events channels per topic to push breaking news to open browsers.

## Try it

1. In the CloudFront console, open **Functions** and create a function.
2. Paste code that returns a `302` redirect when the URI is `/old`, then use the **Test** tab with a viewer request for `/old` and check the result.
3. Publish it only if you have a test distribution; otherwise just test.
4. Clean up: delete the function (testing in the console has no charge).

## Exam tips

- Sub-millisecond header or redirect logic at huge volume: **CloudFront Functions**.
- Edge logic that needs a network call or an origin event: **Lambda@Edge**, deployed from **us-east-1**.
- Server push to browsers: **API Gateway WebSocket API** with connection IDs in **DynamoDB** and the **@connections** API.
- Managed pub/sub to many clients without storing connections: **AWS AppSync** subscriptions or Events.

## Key terms

- **Viewer and origin events:** the points where CloudFront can run code, before or after the cache.
- **Regional edge cache:** a larger CloudFront cache tier between edge locations and the origin.
- **Connection ID:** the identifier API Gateway gives each WebSocket client.
- **@connections API:** the API a backend calls to send to, or close, a WebSocket connection.
