# Final review: designing for the cloud, security and governance (Domains 1 and 2)

Domains 1 and 2 are half of the exam. Their questions are long scenarios where three or four answers would all work. This review shows how to find the one constraint that decides, using six scenarios of the kind you will see.

## How to read a long scenario

1. **Read the last sentence first** and underline the constraint words: *LEAST operational overhead*, *MOST cost-effective*, *fewest changes*, *must not*.
2. **Read the current state**: accounts, Regions, networks, what already exists.
3. **Note what must change**, then remove every answer that breaks a constraint. Of what remains, prefer managed services and the fewest moving parts.

## Scenario 1: orders must never be charged twice

An event-driven order system sometimes delivers the same event twice, and a retry once charged a customer twice. Events for one customer must be processed in order.

- **Answer:** an **SQS FIFO queue** with the **customer ID as the message group ID** for ordering, and an **idempotency key** stored with a **conditional write in DynamoDB** before charging, so a repeat is recognized and skipped.
- **Why not others:** a larger visibility timeout reduces duplicates but can't prevent them; a standard queue doesn't keep order.

## Scenario 2: private, authenticated calls between microservices

Two hundred microservices across thirty accounts call each other over HTTP. Several VPCs have **overlapping CIDR ranges**, and each call must be authorized per service with the least operational overhead.

- **Answer:** **Amazon VPC Lattice**: a service network shared through AWS RAM, services associated from each account, and **auth policies** that check the caller's IAM identity.
- **Why not others:** **AWS Transit Gateway** routes networks but can't join overlapping CIDRs and has no per-request authorization. **AWS PrivateLink** suits exposing one service to many consumers, but one endpoint per pair of services would not scale here.

## Scenario 3: hybrid DNS and a resilient Direct Connect

A data centre must resolve private AWS names, AWS workloads must resolve on-premises names, and the link must survive the loss of a device or a whole location.

- **Answer:** **Route 53 Resolver inbound and outbound endpoints**, with forwarding rules shared to every account through AWS RAM; **AWS Direct Connect** with connections at **two locations**, each on separate devices, through a Direct Connect gateway to a transit gateway. A Site-to-Site VPN backup suits lower budgets.
- **Why not others:** DNS servers on EC2 add patching and are a single point of failure; one connection at one location isn't resilient.

## Scenario 4: a RAG assistant across business units

Five business units want an internal assistant over their own documents. Only approved models may be used, and each unit pays for its own usage.

- **Answer:** **Amazon Bedrock Knowledge Bases** per unit, **application inference profiles** tagged per unit for cost allocation, an **SCP** that denies `bedrock:InvokeModel` on any model ARN that isn't approved, and **Amazon Bedrock Guardrails** on every call.
- **Why not others:** a shared API key with usage spreadsheets fails the cost and control requirements; fine-tuning a model per unit adds cost and doesn't keep answers current.

## Scenario 5: a data perimeter

Data may move only to resources inside the organization, and only identities from the organization may reach company data.

- **Answer:** **VPC endpoint policies** and **SCPs** with `aws:ResourceOrgID`, so principals can only reach resources in the organization; **resource control policies (RCPs)** with `aws:PrincipalOrgID`, so only organization principals reach S3 buckets, KMS keys and other supported resources, whatever each bucket policy says.

## Scenario 6: data residency with evidence

Personal data must stay in two European Regions, and auditors want evidence.

- **Answer:** an **SCP** (or the AWS Control Tower Region deny control) that denies `aws:RequestedRegion` outside the two, with exceptions for global services; **AWS Config** conformance packs to detect drift; an organization **CloudTrail** trail; and **AWS Audit Manager** to collect evidence.

## Common traps

- An answer that works but **adds operational overhead**: self-managed servers, custom scripts or manual steps when a managed feature exists.
- A **single point of failure**: one NAT instance, one connection, one Region when the requirement says otherwise.
- **Long-term credentials**: IAM user access keys when roles, IAM Identity Center or IAM Roles Anywhere would do.

## Try it

Take any five Domain 1 or 2 questions from your first practice exam. For each, write the constraint words and the reason each wrong answer fails. If you can't name the reason, add the topic to your gap list.

## Exam tips

- Overlapping CIDRs plus per-service authorization: **VPC Lattice**.
- Never act twice on one event: **idempotency key with a conditional write**.
- Only organization principals, whatever the resource policy says: **RCPs**.
- Data must stay in named Regions: **SCP on aws:RequestedRegion**.

## Key terms

- **Idempotency key:** a unique value that lets a system recognize and skip a repeated request.
- **Data perimeter:** controls that keep trusted identities, trusted resources and expected networks together.
- **Application inference profile:** a Bedrock resource you tag to track model usage and cost.
