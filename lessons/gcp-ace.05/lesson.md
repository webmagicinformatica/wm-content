# Cloud Asset Inventory and Gemini Cloud Assist: finding and analysing your resources

An auditor asks a simple question: "Which storage buckets in the company can anyone on the internet read, and who holds the Owner role anywhere?" You have 40 projects. Clicking through each one would take a day. **Cloud Asset Inventory** answers in two commands, and **Gemini Cloud Assist** lets you ask similar questions in plain language in the console.

## What Cloud Asset Inventory holds

Cloud Asset Inventory is a metadata store for your resources. For a project, folder or organization it keeps:

- **Resource metadata**: every VM, bucket, cluster, dataset, service account and so on, with its labels, location and state.
- **Policies**: IAM allow policies, and organization policies and access policies.
- **History**: changes over the last five weeks, so you can see what an asset looked like at a point in time.

Enable it with `gcloud services enable cloudasset.googleapis.com`. To read it you need a role such as **Cloud Asset Viewer** (`roles/cloudasset.viewer`) at the level you search, for example on the organization to search everything.

## Searching

Two search commands cover most questions. The `--scope` is a project, folder or organization.

```bash
# Every Compute Engine VM in a folder, with name and location
gcloud asset search-all-resources \
  --scope=folders/123456789 \
  --asset-types="compute.googleapis.com/Instance" \
  --format="table(name.basename(),location,state)"

# Who has Owner, anywhere in the organization
gcloud asset search-all-iam-policies \
  --scope=organizations/987654321 \
  --query="policy:roles/owner"

# Any resource that grants access to allUsers (public)
gcloud asset search-all-iam-policies \
  --scope=organizations/987654321 \
  --query="policy:allUsers"
```

Queries can match fields such as `labels.env:prod`, `location:us-central1` or `state:RUNNING`.

## Exporting and watching

- **Export** a snapshot of all assets, or of their policies, to Cloud Storage or BigQuery with `gcloud asset export`. In BigQuery you can join it with other data, for example to find resources that have no owner label.
- **Feeds** send a message to a Pub/Sub topic every time a matching asset or policy changes (`gcloud asset feeds create`). A feed on IAM policy changes can trigger a Cloud Run function that alerts the security team.

## Who can access what

**Policy Analyzer** (`gcloud asset analyze-iam-policy`) works out effective access through the hierarchy and groups. Ask "which resources can this user reach?" or "who can delete objects in this bucket?". It works through inherited bindings, and with `--expand-groups` it also expands group membership.

## Gemini Cloud Assist

Gemini Cloud Assist is the AI assistant in the Google Cloud console. Among other things, it can answer questions about the resources in your projects in plain language, for example "Which VMs in this project have been idle for a week?" or "Summarise the firewall rules on this network". It uses the same kind of inventory and monitoring data and respects your IAM permissions: it can only see what you can see.

Treat its answers as a fast starting point. Check important ones against the console or `gcloud` before you change or delete anything, and use the exact commands it suggests only after reading them.

## Worked example: the auditor's question

1. Grant yourself Cloud Asset Viewer on the organization.
2. Run the `policy:allUsers` and `policy:allAuthenticatedUsers` searches to list every publicly shared resource.
3. Run the `policy:roles/owner` search and export the results to BigQuery for the audit record.
4. Create a feed for IAM policy changes to a Pub/Sub topic, so new public grants are reported as they happen.

## Try it

1. In your lab project, enable `cloudasset.googleapis.com`.
2. Run `gcloud asset search-all-resources --scope=projects/PROJECT_ID --format="table(assetType,name.basename())"`.
3. Run `gcloud asset search-all-iam-policies --scope=projects/PROJECT_ID --query="policy:roles/owner"`.
4. Open Gemini Cloud Assist in the console and ask which APIs are enabled; compare with `gcloud services list --enabled`.
5. Nothing to clean up: searches create nothing.

## Exam tips

- "Find all resources of a type across many projects" or "list who has a role across the organization" points to Cloud Asset Inventory searches.
- Real-time notification of resource or policy changes: asset feeds to Pub/Sub.
- Analysis in SQL or long-term records: export to BigQuery.
- Effective access questions ("can this user do X?") point to Policy Analyzer.
- Gemini Cloud Assist answers questions about resources but only within your own permissions.

## Key terms

- **Cloud Asset Inventory**: a searchable store of resource metadata and policies, with five weeks of history.
- **Scope**: the project, folder or organization a search covers.
- **Asset feed**: a subscription that sends asset or policy changes to Pub/Sub.
- **Policy Analyzer**: the tool that computes who has effective access to what.
- **Gemini Cloud Assist**: the AI assistant in the Google Cloud console.
