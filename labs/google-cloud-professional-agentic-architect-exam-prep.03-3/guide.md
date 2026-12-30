# Lab: Run a coding agent in a Cloud Workstations sandbox to refactor and speed up a service

**Goal:** Run a coding agent inside a locked-down Cloud Workstations workstation instead of on your own machine. The workstation has no public IP address, stops itself when idle, and reaches the internet only through a Cloud NAT gateway you control. Inside it, you will profile a slow ticket module, ask Gemini CLI to refactor the hot path and add a timing test, check that behaviour did not change, and compare run times. Then you delete everything.

**Where and cost:** Your lab project, in Cloud Shell, the console and the workstation's browser editor. Allow about 30 minutes of hands-on time, plus up to about 20 minutes while the cluster is created.

Cloud Workstations is not free, so read this before you start:

- **Cluster fee:** each cluster has a control-plane fee of about US$0.20 per hour for every hour it exists, even when no workstation is running. Delete it at the end of this lab.
- **Workstation:** while it runs, you pay for the VM plus a management fee per vCPU. For the 2-vCPU machine in this lab, that is roughly US$0.15 to US$0.20 per hour. It stops automatically after 15 idle minutes.
- **Disks and NAT:** a 10 GB home disk and a Cloud NAT gateway cost a few cents for the length of this lab.
- If you finish and clean up in one sitting, expect well under US$1, which free trial credits cover. Check the current Cloud Workstations and Cloud NAT pricing pages for exact rates.
- **Gemini CLI:** it calls Gemini on Agent Platform in your project, so its model calls bill your project, usually well under US$1 here. The free sign-in with a personal Google account ended on 18 June 2026.

**Why Cloud Workstations here?** The lesson on sandboxes compares two Google Cloud options. GKE Sandbox (gVisor pods) suits code that an agent writes and runs by itself, and that lesson's "Try it" already uses it. Cloud Workstations suits a developer who drives the agent interactively in an editor inside your VPC, which is what you do in this lab.

**Before you start**

- You have your `agent-lab-<your initials>` project with its budget alert from the first lab. You are its Owner.
- You have read the lessons "Running coding agents in secure sandboxes: GKE, Cloud Workstations and Antigravity" and "Refactoring, tuning runtimes and patching vulnerabilities with a coding agent".
- You have done the lab on connecting a coding agent to an MCP server, so Gemini CLI is familiar. (The lab on rules, skills and hooks comes after this one.)

## Step 1: Prepare the network and create the cluster

1. Open Cloud Shell. Set variables you will reuse, and enable the APIs:

   ```bash
   PROJECT_ID=$(gcloud config get-value project)
   REGION=us-central1
   gcloud services enable compute.googleapis.com workstations.googleapis.com aiplatform.googleapis.com
   gcloud iam service-accounts create ws-agent --display-name="Workstation coding agent"
   gcloud projects add-iam-policy-binding ${PROJECT_ID} \
     --member="serviceAccount:ws-agent@${PROJECT_ID}.iam.gserviceaccount.com" \
     --role="roles/aiplatform.user" --condition=None
   ```

   The commands report that the APIs and the account are ready. The service account `ws-agent` will be the workstation's only Google Cloud identity. It has one role, Vertex AI User (`roles/aiplatform.user`), the role Gemini CLI needs to call Gemini on Agent Platform. That role can also create some Agent Platform resources, but nothing outside Agent Platform is granted to it.

2. Check that the `default` network has a subnet in `us-central1`:

   ```bash
   gcloud compute networks subnets list --network=default --filter="region:${REGION}"
   ```

   You should see one row named `default`. If you see nothing, see Troubleshooting.

3. Give the workstation private routes out. It will have no public IP, so it needs **Private Google Access** to reach Google APIs and a **Cloud NAT** gateway to reach package sites:

   ```bash
   gcloud compute networks subnets update default --region=${REGION} --enable-private-ip-google-access
   gcloud compute routers create ws-router --network=default --region=${REGION}
   gcloud compute routers nats create ws-nat --router=ws-router --region=${REGION} \
     --auto-allocate-nat-external-ips --nat-all-subnet-ip-ranges
   ```

   Each command reports that it updated or created the resource. In a stricter setup, you would replace the open NAT with egress firewall rules that allow only the hosts the agent needs.

4. Create the cluster. It runs in the background, because it can take about 20 minutes:

   ```bash
   gcloud workstations clusters create agent-cluster --region=${REGION} \
     --network="projects/${PROJECT_ID}/global/networks/default" \
     --subnetwork="projects/${PROJECT_ID}/regions/${REGION}/subnetworks/default" \
     --async
   ```

   The command returns at once with an operation name. The cluster fee starts now.

5. Check progress every few minutes:

   ```bash
   gcloud workstations clusters describe agent-cluster --region=${REGION} --format="value(reconciling)"
   ```

   It prints `True` while the cluster is being created. When it prints nothing or `False`, the cluster is ready. You can also watch **Cloud Workstations > Cluster management** in the console.

   While you wait, read the task brief in Step 4. If Cloud Shell disconnects, open it again and run the `PROJECT_ID=` and `REGION=` lines before you continue.

## Step 2: Create a locked-down configuration and a workstation

1. When the cluster is ready, create the configuration. Each flag is a sandbox or cost control:

   ```bash
   gcloud workstations configs create agent-config \
     --cluster=agent-cluster --region=${REGION} \
     --machine-type=e2-standard-2 \
     --pd-disk-type=pd-balanced --pd-disk-size=10 \
     --pool-size=0 \
     --idle-timeout=900 \
     --running-timeout=3600 \
     --disable-public-ip-addresses \
     --service-account="ws-agent@${PROJECT_ID}.iam.gserviceaccount.com" \
     --service-account-scopes="https://www.googleapis.com/auth/cloud-platform"
   ```

   - `--machine-type=e2-standard-2`: a small 2-vCPU machine keeps the hourly cost low.
   - `--pd-disk-size=10`: the smallest home disk.
   - `--pool-size=0`: no spare VMs are kept warm, so nothing runs when you are not using it.
   - `--idle-timeout=900`: the workstation stops after 15 idle minutes (the value is in seconds).
   - `--running-timeout=3600`: it stops after one hour at most, even if busy.
   - `--disable-public-ip-addresses`: the VM gets no public IP, so it can't be reached from the internet, and its outbound traffic goes through your NAT.

   The command finishes with a message that the configuration was created. It uses the default Code OSS editor image, which includes Gemini CLI. Code in the workstation can act only as `ws-agent`, never as you.

   **UI alternative:** **Cloud Workstations > Workstation configurations > Create**, choose `agent-cluster`, then set the same machine type, idle timeout and running timeout, choose `ws-agent` as the service account, and turn off public IP addresses in the advanced options.

2. Create and start the workstation:

   ```bash
   gcloud workstations create agent-ws --cluster=agent-cluster --config=agent-config --region=${REGION}
   gcloud workstations start agent-ws --cluster=agent-cluster --config=agent-config --region=${REGION}
   ```

   Starting takes a minute or two. The second command returns when the workstation is running.

3. Open it. In the console, go to **Cloud Workstations > Workstations**, find `agent-ws` and click **Launch**. The Code OSS editor opens in a new browser tab. Open a terminal with **Menu > Terminal > New Terminal**.

   **Fallback:** if the browser tab doesn't open, connect from Cloud Shell with
   `gcloud workstations ssh agent-ws --cluster=agent-cluster --config=agent-config --region=${REGION}`
   and do the next steps in that terminal.

## Step 3: Create the slow service and measure it

1. In the workstation terminal, paste this block. It creates a small ticket module with a slow duplicate finder, three unit tests, and a Git repository. The tests use Python's built-in `unittest`, so nothing needs installing.

   ```bash
   mkdir -p ~/ticket-service && cd ~/ticket-service
   cat > tickets.py <<'EOF'
   import random
   import time


   def make_ticket_ids(n, seed=42):
       """Return n ticket IDs such as "T-1234". Some IDs repeat on purpose."""
       rng = random.Random(seed)
       return [f"T-{rng.randint(1, n // 2)}" for _ in range(n)]


   def find_duplicates(ids):
       """Return every ID that appears more than once.

       Each duplicate is listed once, in the order its second copy appears.
       """
       seen = []
       duplicates = []
       for ticket_id in ids:
           if ticket_id in seen:
               if ticket_id not in duplicates:
                   duplicates.append(ticket_id)
           else:
               seen.append(ticket_id)
       return duplicates


   if __name__ == "__main__":
       ids = make_ticket_ids(40_000)
       start = time.perf_counter()
       duplicates = find_duplicates(ids)
       elapsed = time.perf_counter() - start
       print(f"{len(duplicates)} duplicate IDs found in {elapsed:.2f} seconds")
   EOF
   cat > test_tickets.py <<'EOF'
   import unittest

   from tickets import find_duplicates, make_ticket_ids


   class FindDuplicatesTest(unittest.TestCase):
       def test_small_list(self):
           ids = ["T-1", "T-2", "T-1", "T-3", "T-2", "T-1"]
           self.assertEqual(find_duplicates(ids), ["T-1", "T-2"])

       def test_no_duplicates(self):
           self.assertEqual(find_duplicates(["T-1", "T-2", "T-3"]), [])

       def test_known_count(self):
           self.assertEqual(len(find_duplicates(make_ticket_ids(2_000))), 598)


   if __name__ == "__main__":
       unittest.main()
   EOF
   printf '__pycache__/\n' > .gitignore
   git init -q && git add . && git -c user.name=lab -c user.email=lab@example.com commit -qm "Slow ticket service"
   python3 -m unittest -v
   ```

   Expected: three tests run and the last line is `OK`.

2. Time it and profile it. Write down the time from the first command:

   ```bash
   python3 tickets.py
   python3 -m cProfile -s cumtime tickets.py | head -12
   ```

   Expected: `11845 duplicate IDs found in N seconds`, where N is several seconds on this small machine. In the profile, `find_duplicates` has almost all of the cumulative time. That is the hot path. The cause is `ticket_id in seen` on a list, which scans the whole list on every loop, so the work grows with the square of the input size.

## Step 4: Ask the coding agent to refactor and add a timing test

1. Start Gemini CLI from the project folder, set to use your project. Replace `YOUR_PROJECT_ID` with your lab project ID:

   ```bash
   export GOOGLE_GENAI_USE_VERTEXAI=true
   export GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
   export GOOGLE_CLOUD_LOCATION=global
   cd ~/ticket-service && gemini -m gemini-3.8-flash
   ```

   - If it asks how to sign in, choose **Vertex AI**. It uses the `ws-agent` service account, so you don't sign in as yourself.
   - If it asks whether to trust this folder, choose to trust it.
   - If it asks to connect to the Gemini CLI Companion extension, answer yes.

2. Send this task brief. It has a precise goal, constraints and a test that proves success:

   ```text
   Goal: make find_duplicates() in tickets.py fast. The profiler shows it takes almost all the run time,
   because it checks membership in Python lists.
   Constraints: keep the function name, arguments and return value exactly the same, including the order
   of the duplicates. No new dependencies. Edit tickets.py and test_tickets.py only. Do not change or
   delete the existing tests.
   Also add one unittest test, test_large_input_is_fast, that runs find_duplicates on make_ticket_ids(40_000)
   and asserts it finishes in under 0.5 seconds, measured with time.perf_counter.
   Success: python3 -m unittest -v passes. Then run python3 tickets.py and show me git diff.
   ```

3. Read each proposed edit and command before you approve it. Choose the option that allows it **once**. Expect these steps:
   - The agent changes `seen` (and the duplicates check) to use a `set`, which looks items up in constant time, while still appending to the `duplicates` list to keep the order.
   - It adds `test_large_input_is_fast` to `test_tickets.py`.
   - It runs the tests and the script, then shows the diff.

4. Type `/quit` when it is done.

## Step 5: Review the change and compare run times

1. Check the result yourself. The agent's summary is not proof.

   ```bash
   python3 -m unittest -v
   python3 tickets.py
   git diff --stat
   git diff
   ```

   Expected:
   - Four tests run, including `test_large_input_is_fast`, and the last line is `OK`.
   - `11845 duplicate IDs found in 0.0N seconds`: the same count as before, in a few milliseconds instead of several seconds.
   - `git diff --stat` lists only `tickets.py` and `test_tickets.py`.
   - In `git diff`, the three original tests are unchanged, and the function signature and docstring are the same.

2. Note the before and after times. A speed-up of several hundred times is normal for this change.
3. Think about the blast radius. The agent could run any command inside this workstation, but the workstation had no public IP, and its only Google Cloud identity, `ws-agent`, held only the Vertex AI User role. Its outbound traffic went through a NAT gateway that you can remove or restrict. When the work is done, deleting the workstation removes everything it touched.

## Check your work

- `python3 -m unittest -v` shows four tests and `OK`.
- `python3 tickets.py` prints the same count, `11845`, in a small fraction of a second.
- `git diff` shows changes only in `tickets.py` and `test_tickets.py`, with the original tests untouched.
- After the clean-up below, `gcloud workstations clusters list --region=us-central1` and `gcloud compute routers list` show nothing from this lab, and `gcloud iam service-accounts list` no longer lists `ws-agent`.

## Clean up

The cluster bills every hour it exists, so do this now. Run these in Cloud Shell, in this order: a workstation must be deleted before its configuration, and a configuration before its cluster.

```bash
REGION=us-central1
gcloud workstations stop agent-ws --cluster=agent-cluster --config=agent-config --region=${REGION}
gcloud workstations delete agent-ws --cluster=agent-cluster --config=agent-config --region=${REGION} --quiet
gcloud workstations configs delete agent-config --cluster=agent-cluster --region=${REGION} --quiet
gcloud workstations clusters delete agent-cluster --region=${REGION} --quiet
gcloud compute routers nats delete ws-nat --router=ws-router --region=${REGION} --quiet
gcloud compute routers delete ws-router --region=${REGION} --quiet
PROJECT_ID=$(gcloud config get-value project)
gcloud projects remove-iam-policy-binding ${PROJECT_ID} \
  --member="serviceAccount:ws-agent@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user" --condition=None
gcloud iam service-accounts delete "ws-agent@${PROJECT_ID}.iam.gserviceaccount.com" --quiet
```

Each delete reports that the resource was deleted. Deleting the cluster can take several minutes.

Then check that nothing is left:

```bash
gcloud workstations clusters list --region=${REGION}
gcloud compute routers list
```

Both lists should be empty (or show nothing from this lab). You can leave Private Google Access turned on for the `default` subnet; it costs nothing. The project files lived on the workstation's disk, which was deleted with it.

**UI alternative:** in **Cloud Workstations**, delete `agent-ws` under **Workstations**, then `agent-config` under **Workstation configurations**, then `agent-cluster` under **Cluster management**. Then open **Network services > Cloud NAT** to delete `ws-nat`, and **Hybrid Connectivity > Cloud Routers** to delete `ws-router`. Finally, in **IAM & Admin > Service accounts**, delete `ws-agent`.

## Troubleshooting

- **No `default` subnet in `us-central1`.** Your project has no default network. Create one with `gcloud compute networks create default --subnet-mode=auto`, then run Step 1 from point 2 again.
- **Cluster creation fails with an organisation policy error.** A policy may block the images or the Private Service Connect endpoints that Cloud Workstations needs. In a personal lab project this is rare. If you use a company project, ask an admin, or skip to the GKE Sandbox "Try it" in the sandbox lesson instead.
- **The workstation starts, but `gemini` model calls or downloads hang.** Without a public IP, all internet traffic needs the NAT. Check that `gcloud compute routers nats list --router=ws-router --region=us-central1` shows `ws-nat`, then stop and start the workstation.
- **Gemini CLI reports a permission or credentials error.** Check that the three `export` lines are set in this terminal with your project ID, and that the configuration was created with `--service-account`. A new role can take a few minutes to apply.
- **`test_large_input_is_fast` fails or is flaky.** On a busy machine the limit may be tight. Run the tests again. If the new code still takes more than 0.5 seconds, the agent did not remove the list scans; ask it to use sets for both membership checks and run the tests again.
