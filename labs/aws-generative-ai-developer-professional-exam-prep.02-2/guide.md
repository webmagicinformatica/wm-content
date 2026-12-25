# Lab: Keep answering when a model fails: cross-Region inference, fallback and a circuit breaker

**Goal:** see which Regions a cross-Region inference profile can route to, set client timeouts and adaptive retries, and wrap Amazon Bedrock calls in a small circuit breaker that falls back to a second model when the first one keeps failing, while still failing fast on errors that a retry can't fix.

**Where and cost:** your own AWS account, in AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 25 minutes. About 20 short calls to low-cost models cost a fraction of a cent; check the current Amazon Bedrock pricing page. Nothing is left running.

**Before you start:**

- Do the lab "Prepare your account and call Amazon Bedrock from CloudShell" first, and have the **US cross-Region inference profile ID** of your low-cost model (for example Amazon Nova 2 Lite) ready.
- In **Amazon Bedrock > Model catalog**, find a **second** low-cost text model from the same or another provider (for example Amazon Nova Micro) and copy its US cross-Region inference profile ID (it starts with `us.`). This is your fallback.
- Sign in as your admin identity and open **AWS CloudShell** in `us-east-1`.

## 1. See where a cross-Region inference profile can run

```bash
export MODEL_ID="<primary-inference-profile-id>"
export FALLBACK_ID="<fallback-inference-profile-id>"
aws bedrock get-inference-profile --inference-profile-identifier "$MODEL_ID" \
  --query 'models[].modelArn' --output text | tr '\t' '\n'
```

You see one model ARN per Region the profile can send requests to, for example `us-east-1`, `us-east-2` and `us-west-2`. Bedrock picks a Region with capacity for each request: this is the first layer of resilience, and you get it without writing code. You still pay the price of the Region you called from, and your data stays within the profile's geography (here the US).

## 2. Write the resilient client

Create `resilient.py` with `nano resilient.py`, paste, and save (**Ctrl+O**, **Enter**, **Ctrl+X**):

```python
import os
import random
import time

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

PRIMARY = os.environ["MODEL_ID"]
FALLBACK = os.environ["FALLBACK_ID"]
CHAOS = float(os.environ.get("CHAOS", "0"))  # share of primary calls that fail on purpose

# Layer 2: short timeouts and adaptive retries in the SDK itself.
cfg = Config(connect_timeout=5, read_timeout=30, retries={"mode": "adaptive", "max_attempts": 3})
bedrock = boto3.client("bedrock-runtime", region_name="us-east-1", config=cfg)

# Errors worth trying elsewhere. Validation and access errors are not: they would fail on any model.
RETRYABLE = {"ThrottlingException", "ServiceUnavailableException", "ModelNotReadyException",
             "ModelTimeoutException", "InternalServerException"}


class CircuitBreaker:
    """Open after `threshold` failures in a row; stay open for `cooldown` seconds."""

    def __init__(self, threshold=3, cooldown=10):
        self.threshold, self.cooldown = threshold, cooldown
        self.failures, self.opened_at = 0, None

    def allow(self):
        if self.opened_at is None:
            return True
        if time.time() - self.opened_at >= self.cooldown:
            return True  # half-open: let one call try the primary again
        return False

    def success(self):
        self.failures, self.opened_at = 0, None

    def failure(self):
        self.failures += 1
        if self.failures >= self.threshold:
            self.opened_at = time.time()


breaker = CircuitBreaker()


def call(model_id, prompt, chaos=0.0):
    if random.random() < chaos:
        raise ClientError({"Error": {"Code": "ThrottlingException", "Message": "chaos"}}, "Converse")
    r = bedrock.converse(modelId=model_id,
                         messages=[{"role": "user", "content": [{"text": prompt}]}],
                         inferenceConfig={"maxTokens": 60})
    return r["output"]["message"]["content"][0]["text"].strip()


def ask(prompt):
    if breaker.allow():
        try:
            answer = call(PRIMARY, prompt, CHAOS)
            breaker.success()
            return "primary", answer
        except ClientError as e:
            code = e.response["Error"]["Code"]
            if code not in RETRYABLE:
                raise  # fail fast: a fallback would not help
            breaker.failure()
    # Layer 3: a different model answers while the primary is unhealthy.
    return "fallback", call(FALLBACK, prompt)


if __name__ == "__main__":
    for i in range(1, 9):
        state = "open" if breaker.opened_at else "closed"
        who, text = ask(f"In one short sentence, give tip number {i} for writing clear emails.")
        print(f"{i}  breaker={state:6}  {who:8}  {text[:70]}")
        time.sleep(2)
```

The code has three layers:

1. **Cross-Region inference** (step 1) spreads load across Regions.
2. **SDK retries** (`adaptive` mode) retry throttling with backoff and slow the client down when the service pushes back; **timeouts** stop a call hanging for minutes.
3. A **circuit breaker** stops sending traffic to a model that keeps failing, sends it to a **fallback model** instead, and tries the primary again after a cool-down.

## 3. Run it healthy

```bash
python3 resilient.py
```

Eight lines, all `breaker=closed` and `primary`, each with a one-sentence tip.

## 4. Break the primary on purpose

`CHAOS=1` makes every primary call fail with a simulated `ThrottlingException`:

```bash
CHAOS=1 python3 resilient.py
```

Read the pattern:

- Calls 1 to 3: `breaker=closed`, but each is answered by the `fallback` (the primary failed, and the failure count rises).
- From call 4: `breaker=open`. The primary isn't even tried; the fallback answers straight away. Users still get answers, and the struggling model gets no extra load.

Now let half of the primary calls fail:

```bash
CHAOS=0.5 python3 resilient.py
```

You see a mix of `primary` and `fallback`. The breaker opens only after three failures **in a row**; when it does, the fallback answers for the 10-second cool-down, then one call tries the primary again (half-open), and a success closes the breaker.

## 5. Check that bad requests fail fast

A wrong model ID is a `ValidationException`: no retry or fallback can fix it, so the code raises it at once:

```bash
MODEL_ID=us.not-a-real-model-v1:0 python3 resilient.py 2>&1 | tail -1
```

The last line is `botocore.errorfactory.ValidationException: ...`. Falling back here would hide a bug; failing fast makes it visible.

## Check your work

- `get-inference-profile` listed more than one Region for your profile.
- With `CHAOS=1`, the breaker opened after three failures and the fallback model answered every request.
- A wrong model ID raised `ValidationException` instead of falling back.

## Clean up

Nothing runs after the script ends, and there is nothing to delete. Remove the file if you like: `rm resilient.py`. The calls cost a fraction of a cent.

## Troubleshooting

- **`ResourceNotFoundException` from `get-inference-profile`**: you used a model ID, not an inference profile ID; copy the ID that starts with `us.`.
- **`AccessDeniedException` on the fallback**: the second model may need one-time access or use-case details; open it in the Model catalog, or pick another low-cost model.
- **Every line says `fallback` even without chaos**: the primary is failing for real; run `python3 -c "import resilient; print(resilient.call(resilient.PRIMARY, 'hi'))"` to see the error.
