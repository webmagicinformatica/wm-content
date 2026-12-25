# Lab: Ask Gemini Cloud Assist for a design, then read Active Assist recommendations and Service Health

**Goal:** use the help the platform gives an architect. You ask Gemini Cloud Assist to draft a design for a short set of requirements and to explain a trade-off, then you read Active Assist recommendations and insights with the Recommender API, and finally check Personalized Service Health for incidents that affect your project.

**Where and cost:** your `pca-lab` project, mostly in the console, with Cloud Shell for the Recommender API. About 25 minutes. Reading recommendations and Service Health costs nothing. Check the current Gemini Cloud Assist pricing page before you start: if chat in the console is charged for your account type, read steps 1 to 3 and do the rest.

**Before you start:** watch the lesson "Help from the platform: Gemini Cloud Assist, Cloud Hub, Personalized Service Health and Active Assist". Continue in the project from the first lab. Your user account is an Owner of the project. New projects have few recommendations, because Active Assist needs some days of usage; the steps show you where they appear and how to read them.

## Step 1: Turn on Gemini Cloud Assist

1. In Cloud Shell, enable the API that Gemini in Google Cloud uses:

   ```bash
   export PROJECT_ID=$(gcloud config get-value project)
   gcloud services enable cloudaicompanion.googleapis.com
   ```

2. In the console, select the **Gemini** (spark) icon in the top bar to open the Cloud Assist panel. If the panel asks you to enable Gemini Cloud Assist or accept terms, follow its prompt for the `pca-lab` project.

   As an Owner you have the access you need. In a team, grant users the **Gemini for Google Cloud User** role (`roles/cloudaicompanion.user`) instead.

## Step 2: Ask for a design

1. In the Cloud Assist panel, paste this prompt:

   ```
   Propose a Google Cloud architecture for a web shop: stateless web tier,
   relational database, 99.9% availability in one region, users in Europe,
   recovery point objective 15 minutes, recovery time objective 1 hour,
   small team that prefers managed services. List the products, the
   availability design and the backup design.
   ```

   You get a list of services, for example a regional Cloud Run service or managed instance group, Cloud SQL with high availability, and a backup plan. The exact answer varies.

2. Check the answer against what you learnt. Ask a follow-up:

   ```
   Why Cloud SQL high availability instead of a read replica for this RTO?
   What would change if the RTO were 4 hours?
   ```

3. Write down one thing in the answer you agree with and one you would change, with the requirement that decides it. Gemini's design is a draft: you are still the architect.

   If your project shows **Application Design Center** under **Gemini Cloud Assist** or in the navigation menu, you can also ask it to draw the design as an application template. That part is optional.

## Step 3: Ask for a command and a cost question

1. Ask the panel:

   ```
   Give me the gcloud command to list the Compute Engine VMs in this project
   with their zone and machine type.
   ```

   You get a `gcloud compute instances list` command, usually with a `--format` flag. Run it in Cloud Shell. If you have no VMs, it prints `Listed 0 items.`

2. Ask a cost question:

   ```
   Which services cost the most in this project this month?
   ```

   For a lab project, the answer says spend is very small or points you to **Billing > Reports**. Open that page and compare.

## Step 4: Read Active Assist recommendations with the Recommender API

Active Assist gives recommendations (do this) and insights (we noticed this). The Recommender API lets you read them from scripts, for example to feed a weekly FinOps review.

1. Enable the API:

   ```bash
   gcloud services enable recommender.googleapis.com
   ```

2. List IAM recommendations, which suggest removing roles principals don't use:

   ```bash
   gcloud recommender recommendations list --project=$PROJECT_ID \
     --location=global --recommender=google.iam.policy.Recommender \
     --format="table(name.basename(),description,priority,stateInfo.state)"
   ```

   In a new project this often prints `Listed 0 items.` The IAM recommender needs about 90 days of activity before it suggests removals.

3. List idle VM recommendations and machine type (rightsizing) recommendations in your zone:

   ```bash
   for R in google.compute.instance.IdleResourceRecommender google.compute.instance.MachineTypeRecommender; do
     echo "== $R"
     gcloud recommender recommendations list --project=$PROJECT_ID \
       --location=us-central1-a --recommender=$R \
       --format="table(name.basename(),description,primaryImpact.category)"
   done
   ```

   Each prints a list or `Listed 0 items.` Recommendations appear after a VM has run for some days.

4. In the console, open **Recommendations** (search for "Recommendation Hub"). It shows the same items grouped by cost, security, performance, reliability, manageability and sustainability, with an estimated saving where there is one.

## Step 5: Check Personalized Service Health

1. In the console, search for **Service Health** and open it.
2. The **Dashboard** lists active and recent Google Cloud incidents that affect the products and locations your project uses. In most weeks it is empty or shows a resolved incident.
3. Select **Configure alerts** (or open **Monitoring > Alerting > Create policy** and choose Service Health as the source, depending on your console). Look at how you could get an email when an incident affects your project. You don't need to create the alert.

Note the difference: the public Google Cloud Service Health page shows incidents for everyone, while Personalized Service Health filters them to your resources and can alert you.

## Check your work

- Gemini Cloud Assist answered your design prompt, and you wrote one agreement and one change.
- You ran the Recommender API for three recommenders and know why a new project shows few results.
- You opened Personalized Service Health and found where its alerts are set up.

## Clean up

Nothing here costs money to keep. If you won't use Gemini Cloud Assist again, you can disable the API:

```bash
gcloud services disable cloudaicompanion.googleapis.com
```

## Troubleshooting

- **The Gemini icon is missing, or the panel says Gemini isn't available.** Your account type or organization may not offer it. Enable `cloudaicompanion.googleapis.com` and reload the console. If an administrator manages your organization, ask them to turn Gemini Cloud Assist on.
- **`PERMISSION_DENIED` from the Recommender API.** You need a Recommender viewer role for that recommender, for example **IAM Recommender Viewer** or **Compute Recommender Viewer**. Owners have them.
- **`INVALID_ARGUMENT` about the location.** IAM recommendations use `--location=global`; VM recommendations use a zone such as `us-central1-a`.
