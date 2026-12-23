# Lab: Call Nova 2 Lite with Converse and ConverseStream from CloudShell

**Goal:** Write two short Python scripts that call Amazon Nova 2 Lite through the Bedrock Converse API: one that waits for the whole answer and keeps a two-turn conversation, and one that streams the answer as it is generated.

**Where and cost:** Your own AWS account, in AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1. About 20 minutes. The calls cost a fraction of a US cent.

## Before you start

- You are signed in as your admin user with the Region set to us-east-1.
- The scripts use the cross-Region inference profile `us.amazon.nova-2-lite-v1:0`. Nova 2 Lite in us-east-1 is called through this profile, not the bare model ID.

## Step 1: Open CloudShell and check boto3

1. Choose the **CloudShell** icon in the console's top bar.
2. Check the AWS SDK for Python version:

   ```bash
   python3 -c 'import boto3; print(boto3.__version__)'
   ```

3. If the version is older than 1.40, upgrade it for your user:

   ```bash
   pip3 install --user -U boto3
   ```

## Step 2: Send one question with Converse

1. Create the script with the editor of your choice (`nano converse_basic.py`) and paste:

   ```python
   import os
   import boto3

   MODEL_ID = os.environ.get("MODEL_ID", "us.amazon.nova-2-lite-v1:0")
   client = boto3.client("bedrock-runtime", region_name="us-east-1")

   system = [{"text": "You are the help desk assistant for Ridgeway Gear, an outdoor-gear shop. "
                      "Answer in at most three sentences. If you are not sure, say so."}]
   messages = [{"role": "user", "content": [{"text": "Do your tents come with a footprint?"}]}]
   config = {"maxTokens": 300, "temperature": 0.3}

   def ask():
       response = client.converse(modelId=MODEL_ID, system=system,
                                  messages=messages, inferenceConfig=config)
       reply = response["output"]["message"]
       print("".join(b.get("text", "") for b in reply["content"]))
       print("stopReason:", response["stopReason"], "| usage:", response["usage"])
       return reply

   reply = ask()
   ```

2. Save the file and run it:

   ```bash
   python3 converse_basic.py
   ```

   You should see a short answer, then `stopReason: end_turn` and a usage line with `inputTokens`, `outputTokens` and `totalTokens`.

## Step 3: Add a second turn

The Converse API keeps no memory between calls. To continue the conversation, you send the whole history again.

1. Add these lines at the end of `converse_basic.py`:

   ```python
   messages.append(reply)
   messages.append({"role": "user", "content": [{"text": "How much does one cost for the Trail 2 tent?"}]})
   print("--- turn 2 ---")
   ask()
   ```

2. Run the script again. Compare the two usage lines: the second call's `inputTokens` is larger, because it carries the first question and answer as well.

## Step 4: Stream the answer with ConverseStream

1. Create `converse_stream.py`:

   ```python
   import os
   import boto3

   MODEL_ID = os.environ.get("MODEL_ID", "us.amazon.nova-2-lite-v1:0")
   client = boto3.client("bedrock-runtime", region_name="us-east-1")

   response = client.converse_stream(
       modelId=MODEL_ID,
       system=[{"text": "You are the Ridgeway Gear help desk assistant."}],
       messages=[{"role": "user", "content": [{"text": "Give me five tips for drying a wet sleeping bag on a trip."}]}],
       inferenceConfig={"maxTokens": 400, "temperature": 0.3},
   )

   for event in response["stream"]:
       if "contentBlockDelta" in event:
           print(event["contentBlockDelta"]["delta"].get("text", ""), end="", flush=True)
       elif "messageStop" in event:
           print("\nstopReason:", event["messageStop"]["stopReason"])
       elif "metadata" in event:
           print("usage:", event["metadata"]["usage"])
   ```

2. Run it with `python3 converse_stream.py`. The text appears in pieces as it is generated, then the stop reason, then the usage from the `metadata` event.

## Step 5: Hit the token limit

1. In `converse_basic.py`, change the config line to `config = {"maxTokens": 40, "temperature": 0.3}`.
2. Run it again. The answers stop early, and `stopReason` is `max_tokens`. An application should check for this and either raise the limit or tell the user the answer was cut short.
3. Set `maxTokens` back to `300`.

If a call fails with `AccessDeniedException`, check that you are using the `us.` profile ID and that your identity has Bedrock permissions. A `ValidationException` that mentions on-demand throughput means the bare model ID was used instead of the profile.

## Check your work

- `converse_basic.py` prints two answers, each with a `stopReason` and usage, and the second turn uses more input tokens.
- `converse_stream.py` prints the text as it arrives, then the stop reason and usage.
- With `maxTokens` at 40 you saw `stopReason: max_tokens`.

## Clean up

Nothing to delete: keep both scripts in your CloudShell home folder, because later labs reuse them. The calls cost a fraction of a cent.
