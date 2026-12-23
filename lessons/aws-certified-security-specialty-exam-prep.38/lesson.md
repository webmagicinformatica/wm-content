# AWS Shield Standard and Shield Advanced, IoT policies and third-party integrations

An online retailer expects its biggest sale of the year. Last year a DDoS attack during the sale scaled their load balancers and instances so far that the bill doubled, and nobody knew whom to call. In the same company, ten thousand delivery trackers send their location to AWS IoT Core, and one stolen device certificate could publish fake data for all of them. Both are edge problems: traffic arriving from outside, at scale, that you must absorb or contain.

## AWS Shield Standard

**Shield Standard** is on for every AWS customer, automatically and at no extra charge. It protects against the most common **layer 3 and 4** attacks, such as SYN floods and UDP reflection. Protection is strongest for resources at the AWS edge: **Amazon CloudFront**, **Amazon Route 53** and **AWS Global Accelerator**. There is nothing to configure, no response team and no cost protection.

## AWS Shield Advanced

**Shield Advanced** is a paid subscription (a monthly fee with a one-year commitment, plus data transfer charges; check the current pricing page). You turn it on in each account, but an organization with consolidated billing pays the monthly fee once for all its accounts. You choose **protected resources**: CloudFront distributions, Route 53 hosted zones, Global Accelerator accelerators, Application Load Balancers, and Elastic IP addresses (for EC2 instances and Network Load Balancers).

What it adds beyond Standard:

- **Shield Response Team (SRT)**: AWS DDoS experts who help during an attack and can write WAF rules for you. Engaging them requires a Business or Enterprise support plan. With **proactive engagement**, the SRT contacts you when a protected resource's health degrades during an event.
- **Health-based detection**: you associate Route 53 health checks with protected resources, so Shield detects attacks faster and with fewer false alarms, based on whether your application is actually suffering.
- **Automatic application layer DDoS mitigation**: Shield Advanced creates and manages WAF rules in your web ACL to block a layer 7 flood, in Count or Block mode as you choose.
- **Cost protection**: service credits for scaling charges (such as CloudFront, load balancer and EC2 usage) caused by a DDoS attack.
- **Visibility**: detailed attack metrics and reports.
- **AWS WAF at no extra cost** for protected resources, and **AWS Firewall Manager** to apply Shield Advanced protections and WAF policies across all accounts in an organization automatically, including new resources.

Choose Shield Advanced when downtime or attack-driven scaling bills would be very expensive, or when you need experts on call.

## Edge services that absorb DDoS

Some services are designed to absorb attacks before they reach you:

- **Route 53** serves DNS from many edge locations with anycast and shuffle sharding, so a flood hits many servers, not yours.
- **Global Accelerator** gives you static anycast IP addresses at the edge; traffic enters the AWS network close to the user, and malformed traffic is filtered there.
- **CloudFront** caches and terminates connections at the edge.

Putting these in front means your origin's public surface is small.

## AWS IoT Core security

Devices connect to **AWS IoT Core** over MQTT or HTTPS with **mutual TLS**:

- Each device has its own **X.509 certificate**, registered in IoT Core. A certificate can be deactivated or revoked if a device is lost.
- An **IoT policy** (a JSON document, separate from IAM policies) is attached to the certificate. It allows actions such as `iot:Connect`, `iot:Publish`, `iot:Subscribe` and `iot:Receive` on client IDs and topics.
- **Policy variables** make one policy work for every device but limit each to its own resources. `${iot:Connection.Thing.ThingName}` is the name of the thing attached to the connecting certificate; `${iot:ClientId}` is the MQTT client ID.

A least-privilege policy for every tracker:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "iot:Connect",
      "Resource": "arn:aws:iot:us-east-1:111122223333:client/${iot:Connection.Thing.ThingName}"
    },
    {
      "Effect": "Allow",
      "Action": "iot:Publish",
      "Resource": "arn:aws:iot:us-east-1:111122223333:topic/trackers/${iot:Connection.Thing.ThingName}/location"
    }
  ]
}
```

A device can connect only with its own thing name as the client ID and publish only to its own topic. A stolen certificate can't publish for other devices. A policy with `"Resource": "*"` would let any device impersonate any other. **AWS IoT Device Defender** audits can flag overly permissive policies.

## Third-party integrations

- **Third-party WAF rule groups** from AWS Marketplace add vendor-maintained rules to a web ACL.
- **Security Lake** accepts edge and third-party data, such as a CDN's or firewall's logs, as custom sources in **OCSF**, so they can be analysed with AWS logs.
- Security Hub and Amazon EventBridge connect findings to third-party ticketing and response tools.

## Worked example

The retailer signs up for Shield Advanced, protects its CloudFront distribution, Route 53 zone and ALB, associates Route 53 health checks, turns on automatic application layer mitigation and proactive engagement, and uses Firewall Manager to apply the same protection in every account. During the sale, an HTTP flood starts; Shield's managed WAF rules block it, the SRT calls, and the scaling charges are covered by cost protection. For the trackers, every device gets its own certificate and the policy above.

## Try it

1. In the console, open **WAF & Shield > Shield > Overview** and read what is included in Standard and Advanced. Don't sign up for Shield Advanced in a lab account: it has a one-year commitment.
2. In CloudShell, check whether the account has a Shield Advanced subscription:

```bash
aws shield get-subscription-state
```

Expected output: `"SubscriptionState": "INACTIVE"` for most accounts. Nothing is created, so there is nothing to clean up.

## Exam tips

- Layer 3 and 4 protection with no setup and no cost: **Shield Standard**.
- Need DDoS experts, cost protection or automatic layer 7 mitigation: **Shield Advanced**.
- Apply Shield Advanced across an organization's accounts automatically: **Firewall Manager**.
- One IoT policy for many devices, each limited to its own topics: **policy variables** such as `${iot:Connection.Thing.ThingName}`.
- A lost IoT device: deactivate or revoke its **certificate**.

## Key terms

- **Shield Response Team (SRT)**: AWS DDoS experts available with Shield Advanced.
- **Cost protection**: credits for scaling charges caused by DDoS.
- **Protected resource**: a resource added to Shield Advanced.
- **IoT policy**: the JSON policy attached to a device certificate.
- **Policy variable**: a placeholder filled in per connection, such as the thing name.
