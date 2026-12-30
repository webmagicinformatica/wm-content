# Lab: Cut compute and token costs: a Spot VM preemption and a token budget

**Goal:** run a Spot VM with a time limit and a shutdown script, simulate a preemption and see the shutdown script run, then measure Gemini token use on Agent Platform and cut it with a shorter prompt and an output limit.

**Where and cost:** your Google Cloud DevOps lab project, in Cloud Shell and the Google Cloud console. About 30 minutes. A Spot `e2-small` costs a fraction of a cent for the few minutes it runs, and its one-hour run limit stops it if you forget. Counting tokens is free; the three short Gemini calls cost a fraction of a cent.

**Before you start:** continue in Cloud Shell in your `devops-lab-<your initials>` project from the earlier labs. Check that `echo $PROJECT_ID $REGION` prints your project and `us-central1`; if not, set them again as in the first lab.

## 1. Compare Standard and Spot prices

1. In the console, go to **Compute Engine** > **VM instances** > **Create instance**. Don't create anything.
2. Choose region `us-central1` and machine type `e2-small`. Note the **monthly estimate** on the right.
3. In the same **Machine configuration** pane, under **Provisioning model**, set **VM provisioning model** to **Spot**. Note the new monthly estimate, then select **Cancel**.

Spot VMs use spare capacity at a large discount, but Compute Engine can stop them at any time, by default with 30 seconds' notice (a longer preemption notice can be requested). They suit fault-tolerant work: batch jobs, CI runners, rendering, stateless workers.

## 2. Create a Spot VM with guardrails

```bash
export ZONE=us-central1-a
gcloud services enable compute.googleapis.com
gcloud compute instances create spot-worker --zone=$ZONE \
  --machine-type=e2-small --image-family=debian-12 --image-project=debian-cloud \
  --provisioning-model=SPOT --instance-termination-action=STOP \
  --max-run-duration=1h \
  --metadata=serial-port-logging-enable=true,shutdown-script='#!/bin/bash
echo "spot-lab: saving work before shutdown at $(date -u +%H:%M:%S)"'
```

- `--provisioning-model=SPOT` makes it a Spot VM.
- `--instance-termination-action=STOP` stops it (keeping its disk) when it is preempted; `DELETE` would remove it.
- `--max-run-duration=1h` stops it after an hour whatever happens: a cost guardrail for anything temporary.
- The **shutdown script** runs in the notice period: the place to save state or drain work.
- `serial-port-logging-enable=true` copies the VM's serial console to Cloud Logging, so you can read the script's output after the VM has stopped.

Check the settings:

```bash
gcloud compute instances describe spot-worker --zone=$ZONE \
  --format="yaml(scheduling.provisioningModel,scheduling.instanceTerminationAction,scheduling.maxRunDuration,status)"
```

You should see `provisioningModel: SPOT`, `instanceTerminationAction: STOP`, a `maxRunDuration` with `seconds: '3600'` and `status: RUNNING`.

## 3. Simulate a preemption

Wait about a minute for the VM to boot, then:

```bash
gcloud compute instances simulate-maintenance-event spot-worker --zone=$ZONE
gcloud compute instances describe spot-worker --zone=$ZONE --format="value(status)"
```

On a Spot VM, a simulated maintenance event preempts it. The status may show `STOPPING` first; after a minute it is `TERMINATED` (stopped). Find the preemption in the operations log:

```bash
gcloud compute operations list --zones=$ZONE \
  --filter="operationType=compute.instances.preempted" --format="table(name,targetLink.basename(),insertTime)"
```

Now check that the shutdown script ran. Its output reaches Cloud Logging through the serial console log (and usually also the guest agent's script log), so search all fields:

```bash
gcloud logging read 'resource.type="gce_instance" AND "spot-lab: saving work"' \
  --freshness=30m --format="value(timestamp,jsonPayload.message,textPayload)"
```

You should see a line containing `shutdown-script: spot-lab: saving work before shutdown`. If nothing appears, wait a minute and run it again.

## 4. Measure token use before you spend it

On Agent Platform, cost follows **tokens**: what you send (input) and what the model writes (output, including any "thinking"). Turn on the API and pick a model:

```bash
gcloud services enable aiplatform.googleapis.com
export MODEL=gemini-3.8-flash   # or a newer generally available Flash model ID
export AP="https://aiplatform.googleapis.com/v1/projects/${PROJECT_ID}/locations/global/publishers/google/models/${MODEL}"
```

1. Count the tokens in a long, chatty prompt. `countTokens` is free and doesn't run the model:

   ```bash
   LONG="Hello! I hope you are well. I would really appreciate it if you could please take a careful look at the following deployment log line and then tell me, in as much detail as you think is helpful, what you believe might have gone wrong and what I could possibly do about it: ERROR: build step 2 failed: npm ERR! missing script: test"
   curl -s -X POST "${AP}:countTokens" \
     -H "Authorization: Bearer $(gcloud auth print-access-token)" -H "Content-Type: application/json" \
     -d "{\"contents\":[{\"role\":\"user\",\"parts\":[{\"text\":\"${LONG}\"}]}]}"
   ```

   Note `totalTokens`.

2. Run it and read the bill in `usageMetadata`:

   ```bash
   curl -s -X POST "${AP}:generateContent" \
     -H "Authorization: Bearer $(gcloud auth print-access-token)" -H "Content-Type: application/json" \
     -d "{\"contents\":[{\"role\":\"user\",\"parts\":[{\"text\":\"${LONG}\"}]}]}" | jq '.usageMetadata'
   ```

   If you see `null`, run it again without `| jq …` to read the error.

   Note `promptTokenCount`, `candidatesTokenCount` (the answer), `thoughtsTokenCount` if present (the model's reasoning, also billed as output) and `totalTokenCount`.

3. Now a short prompt with an output limit:

   ```bash
   SHORT="In 2 lines: cause and fix. ERROR: build step 2 failed: npm ERR! missing script: test"
   curl -s -X POST "${AP}:generateContent" \
     -H "Authorization: Bearer $(gcloud auth print-access-token)" -H "Content-Type: application/json" \
     -d "{\"contents\":[{\"role\":\"user\",\"parts\":[{\"text\":\"${SHORT}\"}]}],\"generationConfig\":{\"maxOutputTokens\":300}}" \
     | jq '{finish: .candidates[0].finishReason, answer: .candidates[0].content.parts[-1].text, usage: .usageMetadata}'
   ```

   Compare the token counts with step 2. Output tokens usually cost several times more than input tokens, so a tight instruction and a cap save the most. The cap covers thinking tokens as well as the answer. If `finish` is `MAX_TOKENS` and the answer is cut off or `null`, the model used the budget for reasoning: raise the cap (or, on models that support it, lower the thinking level in `generationConfig.thinkingConfig`).

## 5. Write a cost note

In three lines, for your team:

1. Which workloads in your pipeline could run on Spot VMs, and what the shutdown script must do for them.
2. The token saving from step 4 as a percentage, and what it would mean at 10,000 calls a day.
3. When **Provisioned Throughput** would make sense instead of pay-as-you-go (steady, high, predictable token volume that needs guaranteed capacity).

## Check your work

You compared Standard and Spot estimates, created `spot-worker` with a one-hour limit, simulated a preemption, found the preemption operation and the shutdown-script log line, measured tokens for a long and a short prompt and wrote the cost note.

## Clean up

Delete the VM and its disk:

```bash
gcloud compute instances delete spot-worker --zone=$ZONE --quiet
```

The Gemini calls left nothing running. Keep `aiplatform.googleapis.com` enabled if you use it later; otherwise `gcloud services disable aiplatform.googleapis.com`.

## Troubleshooting

- **`ZONE_RESOURCE_POOL_EXHAUSTED` or no Spot capacity:** try `us-central1-b` or `us-central1-c` (`export ZONE=us-central1-b`).
- **The VM is still `RUNNING` after the simulation:** wait a minute and describe it again; preemption takes a few seconds to a minute.
- **No shutdown-script log line:** wait a minute and run the `gcloud logging read` command again; the line comes from the serial-console log or the guest agent's script log, which can take a minute to arrive. Check that the create command included `serial-port-logging-enable=true`.
- **`404` or "model not found" from Agent Platform:** the model may have been replaced since this lab was written. Open the Agent Platform **Model versions** documentation page, copy the newest generally available Gemini Flash model ID into `MODEL`, and set `AP` again.
- **`jq: command not found`:** Cloud Shell includes `jq`; outside Cloud Shell, drop the `| jq …` part and read the JSON.
