# Troubleshooting access denied: error messages, the Policy Simulator and CloudTrail

It's late, a deployment is blocked, and the only clue is `AccessDenied`. The tempting fix is to attach `AdministratorAccess` "just to test". That hides the real cause and leaves a hole behind. A calm, layer-by-layer approach finds the policy that said no, usually in a few minutes.

## Read the message first

For many services, the access denied message tells you a lot:

```
User: arn:aws:sts::111122223333:assumed-role/app-dev/asha is not authorized to perform:
s3:PutObject on resource: "arn:aws:s3:::example-reports/q3.csv"
with an explicit deny in a service control policy
```

It names the **principal** (here a role session), the **action**, the **resource** and, for many services, the **policy type** that caused the denial. The common endings:

| Ending | Where to look |
|---|---|
| `with an explicit deny in a service control policy` | An SCP on the account, an OU or the root |
| `with an explicit deny in a resource control policy` | An RCP on the resource's account, an OU or the root |
| `with an explicit deny in a resource-based policy` | The bucket, key, queue or topic policy |
| `with an explicit deny in an identity-based policy` | A Deny statement attached to the user, group or role |
| `because no identity-based policy allows the ... action` | Nothing grants it: add a least-privilege allow |
| `because no permissions boundary allows the ... action` | The boundary caps it |
| `because no session policy allows the ... action` | The session was created with a narrower session policy |

"Explicit deny" means a Deny statement matched. "No ... allows" means an implicit deny: nothing granted it, or a guardrail didn't include it. Some messages also include the ARN of the policy involved; check the current documentation for which services and cases do this.

## Encoded messages

Some services, notably Amazon EC2, return an **encoded authorization message** instead of the full text, because the detail can be sensitive. Decode it with AWS STS (the caller needs `sts:DecodeAuthorizationMessage`):

```bash
aws sts decode-authorization-message \
  --encoded-message "<paste the encoded message>" \
  --query DecodedMessage --output text
```

The output is JSON showing whether the request was allowed, which statements matched, and the full request context (principal, action, resource, conditions).

## Find the event in CloudTrail

Every denied API call that CloudTrail records has an error code:

- `AccessDenied` for most services.
- `UnauthorizedOperation` for Amazon EC2 (shown in CloudTrail as `Client.UnauthorizedOperation`).

In the CloudTrail console, **Event history** keeps 90 days of management events and lets you filter by user name, event name or resource. Open the event and read `errorCode`, `errorMessage`, `userIdentity` (who really made the call) and `requestParameters`. Data events, such as S3 object reads, appear only if a trail records them.

CloudTrail often reveals the real failing action. An `s3:GetObject` that fails may actually be a `kms:Decrypt` denial on the key that encrypts the object.

## The IAM Policy Simulator

The **IAM Policy Simulator** tests a user's, group's or role's policies against chosen actions and resources without making real calls. It evaluates identity-based policies and permissions boundaries, and you can add a resource-based policy for supported services and fill in condition values such as the source IP. It shows which statement allowed or denied each action. It also evaluates the SCPs that apply to the account, but not RCPs, and its results can differ from the live environment, so confirm a fix with a real call afterwards.

CLI version:

```bash
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::111122223333:role/app-dev \
  --action-names s3:PutObject kms:GenerateDataKey \
  --resource-arns "arn:aws:s3:::example-reports/*"
```

## The usual suspects

- **Missing KMS key permission.** Reading an SSE-KMS object needs `kms:Decrypt`; writing needs `kms:GenerateDataKey`. Both the key policy and the identity policy must allow it.
- **Bucket policy deny.** A deny on `aws:SecureTransport`, `aws:SourceVpce` or `aws:SourceIp` stops callers that don't match, including administrators.
- **Wrong Region in a condition.** An SCP that limits `aws:RequestedRegion` blocks a call to an unapproved Region, and global services such as IAM need to be exempted.
- **Missing `iam:PassRole`.** Creating a Lambda function or launching an instance with a role fails if the caller can't pass that role.
- **Wrong identity.** The caller isn't who you think: a different profile, role or account.

## A five-step checklist

1. **Read the message**: principal, action, resource, policy type.
2. **Confirm the identity**: run `aws sts get-caller-identity`.
3. **Find the event** in CloudTrail and note the real action that failed.
4. **Walk the layers**: explicit denies (SCP, RCP, resource, identity), then the allows (identity or resource policy, key policy, trust policy), then the fences (boundary, session policy).
5. **Fix the smallest thing** and test with the simulator, then with a real call. Never leave a temporary admin policy behind.

## Worked example

A Lambda role can't write reports to S3. The message ends `because no identity-based policy allows the kms:GenerateDataKey action`. The bucket uses SSE-KMS. The role's policy allows `s3:PutObject` but not the key. You add `kms:GenerateDataKey` on that key's ARN, confirm the key policy lets IAM policies in the account take effect, and the write succeeds.

## Try it

1. In CloudShell (us-east-1), run `aws sts get-caller-identity` and note which identity you really use.
2. Open the IAM Policy Simulator, choose one of your roles, and simulate `iam:CreateUser` and `s3:ListAllMyBuckets`. Expand each result to see which statement decided it.
3. Open CloudTrail **Event history**, filter by **Event name** (for example `ConsoleLogin`), open an event and find `userIdentity` and, if present, `errorCode`.

Nothing is created, so there is nothing to clean up.

## Exam tips

- "with an explicit deny in a service control policy" means fix the SCP (in the management account or delegated admin), not the user's policy.
- EC2 returns encoded messages: decode them with `aws sts decode-authorization-message`.
- An S3 access denied on an encrypted object is often a **KMS** permission, in the key policy or the IAM policy.
- `iam:PassRole` is required whenever you give a role to a service.
- The Policy Simulator tests policies without real calls; CloudTrail shows what actually happened.

## Key terms

- **Explicit deny**: a matching Deny statement.
- **Implicit deny**: no policy allowed the request.
- **Encoded authorization message**: a protected error detail, decoded with AWS STS.
- **IAM Policy Simulator**: a tool that evaluates policies against chosen actions.
- **errorCode**: the CloudTrail field that records `AccessDenied` or `UnauthorizedOperation`.
