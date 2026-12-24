# Lab: Least privilege and audit logs in a Google Cloud project

**Goal:** see basic and predefined IAM roles, grant and remove a role, find both actions in the audit logs, and look at Security Command Center.

**Where and cost:** your own Google Cloud project with the free trial or billing, in the Google Cloud console. Nothing in this lab costs money if you keep Security Command Center on its Standard tier. About 30 minutes.

**Before you start**

- Use the trial project from the Cloud Run lab, with its budget alert, or create a new project and set a budget first (**Billing** > **Budgets and alerts**).
- You need to be the project **Owner** to grant roles.
- Ideally, have a second personal Google account you own. If you don't, you can still read the roles and logs; skip the grant step.

## Look at principals and roles

1. Open the navigation menu > **IAM and Admin** > **IAM**.
2. On the **Permissions** (or **View by principals**) tab, read the list of **principals** (users, groups and service accounts) and their **roles**.
3. Note which roles are **basic roles**, **Owner**, **Editor** and **Viewer**, which grant broad access across the whole project. Note any **predefined roles**, such as **Cloud Run Admin**, which grant access to one service.

## Grant and remove a predefined role

1. Select **Grant access**.
2. In **New principals**, enter your second Google account's address.
3. In **Select a role**, search for and choose **Storage Object Viewer**. It allows reading objects in Cloud Storage, and nothing else.
4. Select **Save**. The principal appears in the list with that role.
5. Now remove it: select the **pencil** (edit) icon on that row, select the **bin** icon next to the role, and **Save**. Or tick the row and select **Remove access**.

Command-line fallback, in Cloud Shell (replace the project ID and address):

```bash
gcloud projects add-iam-policy-binding PROJECT_ID \
  --member="user:second-account@example.com" --role="roles/storage.objectViewer"
gcloud projects remove-iam-policy-binding PROJECT_ID \
  --member="user:second-account@example.com" --role="roles/storage.objectViewer"
```

## Find the audit log entries

1. Open **Logging** > **Logs Explorer**.
2. In the query box, paste:

   ```text
   protoPayload.methodName="SetIamPolicy"
   ```

3. Set the time range to the last hour and select **Run query**.
4. You should see two entries: one for the grant and one for the removal. Expand one and find `protoPayload.authenticationInfo.principalEmail` (who did it) and the **timestamp** (when).

These are **Admin Activity audit logs**. They are always on and record who changed what, and when.

## Look at Security Command Center

1. In the search bar, type `Security Command Center` and open it.
2. If you are asked to activate it, choose the **Standard** tier only. **Don't start a Premium or Enterprise trial**: trials of paid tiers can lead to charges. If activation needs an organisation or isn't available for your project, read the product's overview page instead.
3. Open the **Overview** or **Findings** page and read two **findings** or recommendations, for example a public bucket or a missing setting. If there are none, read the posture summary.

## Write three lines

1. Why basic roles break least privilege: they grant broad access across a project, far more than most people need.
2. What the audit log proves: who changed access, and when, which supports investigations and compliance.
3. One thing Security Command Center would tell a security lead: for example, which resources are misconfigured and how serious each finding is.

## Check your work

You granted and removed a predefined role, found both events in the audit logs, looked at Security Command Center and wrote the three lines.

## Clean up

Check on the **IAM** page that the role you granted is gone. Keep the project and its budget for the cost lab, or shut it down (**IAM and Admin** > **Settings** > **Shut down**) if you made it only for this lab. Nothing here costs money.
