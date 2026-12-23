# AWS WAF: web ACLs, managed rule groups, rate-based rules and bot control

Your login page suddenly gets 50,000 requests a minute from a few hundred addresses, and a scanner is trying SQL injection on your search API. You want to block both, without blocking real customers by mistake. AWS WAF is a web application firewall: it inspects each HTTP request before it reaches your application and decides, rule by rule, what to do with it.

## Where AWS WAF attaches

You attach a **web ACL** (web access control list) to a resource:

- Amazon CloudFront distributions;
- Application Load Balancers;
- Amazon API Gateway REST APIs;
- AWS AppSync GraphQL APIs;
- Amazon Cognito user pools;
- AWS App Runner services;
- AWS Verified Access instances.

A web ACL for CloudFront is **global** (you create it with the CloudFront scope, managed from us-east-1). A web ACL for the others is **regional** and must be in the same Region as the resource. AWS WAF does not attach to a Network Load Balancer or directly to an EC2 instance.

## How a web ACL works

A web ACL holds **rules** and **rule groups**, each with a **priority**. AWS WAF checks them in priority order, lowest number first.

| Action | What happens |
|---|---|
| **Allow** | The request goes through; evaluation stops |
| **Block** | AWS WAF returns an error (403 by default, or a custom response); evaluation stops |
| **Count** | AWS WAF counts the match, adds any labels and moves on to the next rule |
| **CAPTCHA** | The client must solve a puzzle unless it has a valid token |
| **Challenge** | The browser must run a silent check unless it has a valid token |

If no rule ends the evaluation, the web ACL's **default action** (Allow or Block) applies. Each rule uses **web ACL capacity units (WCUs)**; complex rules use more, and a web ACL has a capacity limit, so check the current quotas.

## Managed rule groups

**AWS managed rule groups** are maintained by AWS:

- **Core rule set**: common web exploits, including many OWASP Top 10 patterns.
- **Known bad inputs**: request patterns linked to known vulnerabilities.
- **SQL database**: SQL injection patterns.
- **Amazon IP reputation list**: addresses linked to bots and threats.
- **Bot Control**: identifies and manages bots, with common and targeted levels.
- **Account Takeover Prevention (ATP)**: watches login requests for credential stuffing and stolen credentials.

Bot Control and ATP are charged by request on top of the base WAF price. You can also buy **third-party rule groups** from sellers in AWS Marketplace. For any rule group, you can override individual rule actions, for example set one noisy rule to Count.

## Custom rules

- **Geo match**: the country the request comes from.
- **IP set**: a list of addresses or CIDR ranges to allow or block.
- **Regex pattern set** and **string match**: patterns in the URI, query string, headers or body.
- **Size constraint**: for example, block bodies larger than your API ever needs.
- **Labels**: a rule can add a label to a request; a later rule can match that label. Managed rule groups add labels too, such as a bot's category, so you can build your own decisions on them.

## Rate-based rules

A **rate-based rule** counts requests for each value of an **aggregation key** over an evaluation window (5 minutes by default) and acts on keys that go over your limit. Aggregation keys:

- **Source IP** (the default);
- **Forwarded IP**, from a header such as `X-Forwarded-For`, when a proxy sits in front;
- **Custom keys**, alone or combined: a header, cookie, query argument, label namespace, HTTP method, URI path, or a JA3 or JA4 fingerprint;
- or **count all** requests that match a scope-down statement.

A **scope-down statement** limits the rule to some requests, such as `POST /login`.

## Client fingerprints: JA3 and JA4

When a client starts a TLS connection, its first message (the ClientHello) has a pattern that depends on the client software. **JA3** and **JA4** turn that pattern into a fingerprint. A botnet that rotates through thousands of IP addresses often keeps the same fingerprint, so you can match or rate-limit on the fingerprint instead of the address. Check the documentation for which resource types support fingerprint fields.

## Testing, logs and sampled requests

- Add a new rule in **Count** mode first. Watch its matches for a few days, then switch it to Block.
- **Sampled requests** in the console show recent requests that matched each rule.
- **CloudWatch metrics** show allowed, blocked and counted requests per rule.
- **WAF logs** record every inspected request, with the rule that matched and its labels. Send them to CloudWatch Logs, S3 or Amazon Data Firehose; the destination name must start with `aws-waf-logs-`.

## Worked example

A rate-based rule that counts more than 100 requests per IP in 5 minutes, in Count mode, as JSON for the API or CLI:

```json
{
  "Name": "rate-limit-per-ip",
  "Priority": 1,
  "Statement": {
    "RateBasedStatement": {
      "Limit": 100,
      "EvaluationWindowSec": 300,
      "AggregateKeyType": "IP"
    }
  },
  "Action": { "Count": {} },
  "VisibilityConfig": {
    "SampledRequestsEnabled": true,
    "CloudWatchMetricsEnabled": true,
    "MetricName": "rate-limit-per-ip"
  }
}
```

The team places it before the managed rule groups, runs it in Count for a week, checks that no real customer reaches 100 requests in 5 minutes, then changes the action to `"Block": {}`.

## Try it

1. In the console, open **WAF & Shield**. The newer console calls a web ACL a **protection pack (web ACL)**; these steps use the standard console, which you can open from the navigation pane. Open **Web ACLs**, choose **Create web ACL**, **Resource type: Regional resources**, Region us-east-1, **Name:** `demo-acl`.
2. Add the **Core rule set** managed rule group and a rate-based rule with limit `100`, both with action **Count** (for the rule group, **Override all rule actions** to Count).
3. Default action **Allow**, then create it without associating a resource, and look at the **Rules** tab and capacity used.
4. Clean up: select `demo-acl` and **Delete**. A web ACL is billed per month, prorated, so delete it the same day.

## Exam tips

- A new rule that might block real users: deploy it in **Count** mode, check sampled requests and logs, then switch to Block.
- Clients behind a proxy or CDN: rate-limit on the **forwarded IP** header, not the source IP.
- Bots rotating IP addresses: use **JA3/JA4 fingerprints**, Bot Control or a custom aggregation key, not an IP set.
- WAF can't protect an NLB or an EC2 instance directly; put CloudFront or an ALB in front.
- WAF log destinations must be named with the `aws-waf-logs-` prefix.

## Key terms

- **Web ACL**: the set of rules attached to a resource.
- **Rule group**: a reusable set of rules, managed by AWS, a seller or you.
- **Default action**: what happens to requests no rule ends.
- **Rate-based rule**: a rule that acts when a key exceeds a request rate.
- **Label**: a tag a rule adds to a request for later rules to match.
