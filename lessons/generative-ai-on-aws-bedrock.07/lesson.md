# Authentication: IAM roles, SigV4 and Amazon Bedrock API keys

A teammate pastes a long-lived access key into a Python file "just for testing", and the file ends up in a shared repository. Someone else wants to try the OpenAI SDK against Bedrock and asks where the API key comes from. Authentication is where small shortcuts turn into real incidents, so it is worth getting right from the first script.

## The default: SigV4 with IAM credentials

When you use an AWS SDK such as boto3, every request is signed with **Signature Version 4 (SigV4)**. The SDK takes IAM credentials, signs the request with them, and AWS checks the signature. You never build the signature yourself.

Where the credentials come from depends on where your code runs:

| Where the code runs | Credentials to use |
|---|---|
| AWS CloudShell | Your console session, automatically |
| Your laptop | Short-lived credentials from IAM Identity Center (`aws sso login`) |
| AWS Lambda, Amazon ECS, Amazon EC2, Amazon Bedrock AgentCore | An **IAM role** attached to the function, task, instance or agent |

On AWS, always use a role. The SDK picks up the role's temporary credentials automatically and refreshes them, so there is no key to store, rotate or leak.

## IAM decides what a caller may do

Signing proves who you are. An IAM policy decides what you may do. For model calls, the actions are:

- `bedrock:InvokeModel`, for InvokeModel and Converse;
- `bedrock:InvokeModelWithResponseStream`, for the streaming versions, including ConverseStream.

Scope them to the exact models or inference profiles the application needs:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
      "Resource": "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-micro-v1:0"
    }
  ]
}
```

With this policy, the help-desk application can call Nova Micro and nothing else.

## Amazon Bedrock API keys

Some tools expect a simple API key instead of SigV4, for example the OpenAI and Anthropic SDKs. For these, Bedrock offers **Amazon Bedrock API keys**: bearer tokens that work only for Bedrock.

- Set the key in the environment variable `AWS_BEARER_TOKEN_BEDROCK`, which recent AWS SDKs read for Bedrock calls, or pass it as the `api_key` of an OpenAI or Anthropic SDK client.
- **Short-term keys** last as long as the session they come from, up to 12 hours. They are generated from your current IAM credentials.
- **Long-term keys** are tied to an IAM user, with an expiry date you choose when you create them in the Bedrock console.

AWS guidance is clear: prefer temporary IAM credentials or short-term keys. Use long-term keys only for exploration, always with an expiry, and never commit them to a repository or put them in a file.

## A key is not a permission

An API key does not grant access by itself. It stands for an IAM identity, and that identity still needs a policy that allows the Bedrock actions. If the identity behind the key has no `bedrock:InvokeModel` permission for a model, the key can't call it.

Organisations can also restrict or block Bedrock API keys entirely with IAM and organisation policies, for example to allow only short-term keys. If a key is refused in a company account, check with whoever manages those policies.

Bedrock API keys also cover only the Amazon Bedrock and Bedrock Runtime APIs. They don't work for the Agents for Amazon Bedrock APIs, which include knowledge-base queries with Retrieve and RetrieveAndGenerate, so code that queries a knowledge base signs its requests with IAM credentials.

## Worked example: an API key in CloudShell

First save a tiny script as `converse_hello.py`:

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
resp = client.converse(
    modelId="amazon.nova-micro-v1:0",
    messages=[{"role": "user", "content": [{"text": "Hello"}]}],
)
print(resp["output"]["message"]["content"][0]["text"])
```

Then, to try a key without writing it into a file or your shell history:

```bash
read -s AWS_BEARER_TOKEN_BEDROCK
export AWS_BEARER_TOKEN_BEDROCK
python3 converse_hello.py
unset AWS_BEARER_TOKEN_BEDROCK
```

`read -s` waits for you to paste the key without showing it. When the variable is set, recent versions of boto3 send it as a bearer token on the Converse call. `unset` removes it when you are done. In CloudShell you don't need a key at all, because your console session already signs requests; this is only to see how a key behaves.

## Try it

1. Open AWS CloudShell and run `aws sts get-caller-identity` to see which identity signs your requests.
2. In the IAM console, look at the policies attached to your admin identity and find the permission that covers `bedrock:InvokeModel`.
3. Read the IAM policy example above and change the model ARN to Nova Lite's, `amazon.nova-lite-v1:0`.

If you created a long-term API key to experiment, delete it in the Bedrock console under API keys when you finish.

## Common mistakes

- Storing access keys in code or in a file on a server instead of using an IAM role.
- Creating a long-term API key without an expiry, or committing it to a repository.
- Thinking a key bypasses IAM; the identity behind it still needs permissions.
- Allowing `bedrock:*` on every resource when the application needs one model.

## Key terms

- **SigV4**: AWS's request signing process, done for you by the SDKs.
- **IAM role**: an identity with temporary credentials that AWS services assume for your code.
- **Amazon Bedrock API key**: a bearer token for Bedrock only, short-term or long-term.
- **AWS_BEARER_TOKEN_BEDROCK**: the environment variable that holds a Bedrock API key.
- **Least privilege**: allowing only the actions and resources a caller needs.
