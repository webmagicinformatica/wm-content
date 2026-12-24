# Lab: Grant, test and trim access with IAM roles and a custom role

**Goal**: read your project's allow policy, grant a role that expires on its own, build a least-privilege custom role, ask Policy Troubleshooter why an account can or can't do something, and remove a binding cleanly.

**Where and cost**: your lab project, in Cloud Shell and the console's **IAM & Admin** pages. About 25 minutes. IAM is free.

**Before you start**

- Continue in Cloud Shell with your lab project. Run `echo $PROJECT_ID` to check your variables are loaded.
- For the temporary grant, you need a second Google account you control, such as a spare Gmail address or a colleague who agrees to help. If you don't have one, skip that part and use Policy Troubleshooter on your own account.
- Set two variables. Replace the second address with your test account:

  ```bash
  export ME=$(gcloud config get-value account)
  export TESTER=your.second.account@gmail.com
  ```

## Read the allow policy

1. Print the full policy in YAML:

   ```bash
   gcloud projects get-iam-policy $PROJECT_ID --format=yaml
   ```

   You'll see `bindings`, each with a `role` and a list of `members` such as `user:you@example.com` with `roles/owner`, and service agents such as `serviceAccount:service-...@compute-system.iam.gserviceaccount.com`. At the end is an `etag`, which protects against two people changing the policy at once.
2. Show it as a table, one row per member and role:

   ```bash
   gcloud projects get-iam-policy $PROJECT_ID \
     --flatten="bindings[].members" \
     --format="table(bindings.role,bindings.members)"
   ```

3. In the console, open **IAM & Admin > IAM**. The **View by principals** tab shows the same grants. Switch to **View by roles** to compare.

## Grant a role that expires

A condition on the binding makes access end by itself, which is safer than remembering to remove it.

1. Work out a time two hours from now in UTC:

   ```bash
   export EXPIRES=$(date -u -d "+2 hours" +%Y-%m-%dT%H:%M:%SZ)
   echo $EXPIRES
   ```

2. Grant Viewer with the condition:

   ```bash
   gcloud projects add-iam-policy-binding $PROJECT_ID \
     --member="user:$TESTER" --role="roles/viewer" \
     --condition="expression=request.time < timestamp('$EXPIRES'),title=expires-2h,description=Temporary lab access"
   ```

   gcloud prints the updated policy. The new binding has a `condition` block with your title and expression.
3. In **IAM & Admin > IAM**, the test account now shows **Viewer** with a condition icon. Hover over it to read the expiry.

The console does the same from **Grant access**: add the principal, choose **Basic > Viewer**, then **Add IAM condition**, with **Condition type** set to **Expire access** and the date and time.

## Build a custom role

Predefined roles are maintained by Google, but some grant more than a job needs. A custom role holds only the permissions you list.

1. Copy the predefined Compute Viewer role into your project:

   ```bash
   gcloud iam roles copy --source="roles/compute.viewer" \
     --destination=labInstanceReader --dest-project=$PROJECT_ID
   ```

   gcloud prints the new role with a long list of `includedPermissions`.
2. Trim it to just what's needed to see VM instances:

   ```bash
   gcloud iam roles update labInstanceReader --project=$PROJECT_ID \
     --title="Lab instance reader" \
     --permissions=compute.instances.get,compute.instances.list,compute.zones.list,resourcemanager.projects.get
   ```

   If gcloud asks to confirm, answer `Y`.
3. Describe the result:

   ```bash
   gcloud iam roles describe labInstanceReader --project=$PROJECT_ID
   ```

   `includedPermissions` now lists only the four permissions, and `name` is `projects/gcf-lab-ab/roles/labInstanceReader`. In the console, it's under **IAM & Admin > Roles**, with type **Custom**.

Custom roles don't get new permissions when Google adds them to the predefined role, so you maintain them yourself.

## Ask Policy Troubleshooter

1. Check whether your own account can delete VMs in the project:

   ```bash
   gcloud policy-troubleshoot iam \
     //cloudresourcemanager.googleapis.com/projects/$PROJECT_ID \
     --principal-email=$ME --permission=compute.instances.delete
   ```

   The output shows an overall access state of granted, and the binding that grants it: `roles/owner` on your project. If you see an error about an API, enable it with `gcloud services enable policytroubleshooter.googleapis.com` and run the command again.
2. Run the same check for `$TESTER` if you granted Viewer. The access state is not granted: Viewer can list VMs but not delete them.
3. In the console, the same tool is at **IAM & Admin > Policy Troubleshooter**. Enter the principal email, the resource and the permission, and choose **Check access**.

## Remove the binding

A conditional binding is removed by naming the same condition, or with `--all` to remove every binding for that member and role:

```bash
gcloud projects remove-iam-policy-binding $PROJECT_ID \
  --member="user:$TESTER" --role="roles/viewer" --all
```

Confirm it's gone:

```bash
gcloud projects get-iam-policy $PROJECT_ID \
  --flatten="bindings[].members" --filter="bindings.members:$TESTER" \
  --format="table(bindings.role)"
```

The table is empty.

## Check your work

- `gcloud iam roles describe labInstanceReader --project=$PROJECT_ID` shows the custom role with four permissions.
- Policy Troubleshooter explained why your account can delete VMs (and, if you used a test account, why it can't).
- The temporary Viewer binding was added and then removed, and the last command prints nothing for the test account.

## Clean up

Delete the custom role:

```bash
gcloud iam roles delete labInstanceReader --project=$PROJECT_ID
```

A deleted custom role is kept for 7 days in case you want to undelete it, and its ID can't be reused for a while after that. Keep the lab project for the next lab; the last lab deletes it.
