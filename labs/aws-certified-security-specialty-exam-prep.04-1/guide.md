# Lab: Create an organization, an OU and a region-restriction SCP

**Goal**: build a small AWS Organizations structure with two organizational units (OUs), write a service control policy (SCP) that keeps accounts in us-east-1 without breaking global services, attach it to a Sandbox OU, and explain why it doesn't affect your own management account.

**Where and cost**: your own AWS account, in the AWS console in your browser (CloudShell is optional for the CLI fallback). About 20 minutes. AWS Organizations, OUs and SCPs have no charge.

**Before you start**

- Use a lab account that is **not** already a member of another organization. When you create the organization, this account becomes its **management account**.
- On a Free plan account (opened on or after 15 July 2025), creating an organization **upgrades the account to the Paid plan**, and you can no longer use or earn Free Tier credits: usage is then billed at normal rates. Skip this lab if you want to stay on the Free plan.
- If your lab account already has its own organization (for example because you enabled IAM Identity Center earlier), skip step 1, use that organization, and don't delete it in the clean-up.
- Sign in as an IAM user or role with administrator access (not the root user).
- AWS may send a verification email to the account's email address. You don't need to verify it for this lab, because you won't invite any accounts.
- Keep a text editor open to copy IDs such as the root ID (`r-...`) and OU IDs (`ou-...`).

## Step 1: Create the organization

1. Open the AWS Organizations console (search for **Organizations** in the top search bar).
2. Choose **Create an organization**. Confirm if asked.
3. You land on **AWS accounts**. You should see a tree with **Root** at the top and one account under it, marked **management account**.

## Step 2: Create the Security and Sandbox OUs

1. On **AWS accounts**, select the check box next to **Root**.
2. Choose **Actions > Organizational unit > Create new**.
3. Organizational unit name: `Security`. Choose **Create organizational unit**.
4. Select **Root** again and repeat with the name `Sandbox`.
5. The tree now shows **Root**, with **Security** and **Sandbox** below it, and your management account still directly under Root.

## Step 3: Enable the SCP policy type

1. In the left navigation, choose **Policies**.
2. Choose **Service control policies**.
3. Choose **Enable service control policies**.
4. The list now shows one AWS-managed policy, **FullAWSAccess**. AWS attaches it to the root, every OU and every account, so nothing is blocked until you add deny statements.

## Step 4: Create the region-restriction SCP

1. Still in **Policies > Service control policies**, choose **Create policy**.
2. Policy name: `scs-lab-deny-regions`. Description: `Deny actions outside us-east-1 except global services`.
3. In the **Policy** JSON editor, delete the sample and paste:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyOutsideUsEast1",
      "Effect": "Deny",
      "NotAction": [
        "iam:*",
        "organizations:*",
        "sts:*",
        "cloudfront:*",
        "route53:*",
        "support:*",
        "budgets:*"
      ],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "aws:RequestedRegion": ["us-east-1"]
        }
      }
    }
  ]
}
```

4. Choose **Create policy**. The editor checks the syntax; if it shows an error, compare the brackets and quotes with the block above.

How to read it: the statement **denies** every action **except** the ones in `NotAction`, whenever the Region in the request is not us-east-1. IAM, Organizations, STS, CloudFront, Route 53, Support and Budgets are global or served from us-east-1, so they are exempt and keep working. A real organization may need more exceptions; check the AWS documentation for global services.

## Step 5: Attach the SCP to the Sandbox OU

1. Choose the policy name `scs-lab-deny-regions` in the list.
2. Open the **Targets** tab and choose **Attach**.
3. Select **Sandbox** (expand **Root** if needed) and choose **Attach policy**.
4. The **Targets** tab now lists **Sandbox**.

## Step 6: View the OU's policies

1. Go to **AWS accounts** and choose the **Sandbox** OU name.
2. Open the **Policies** tab. Under **Service control policies** you should see two policies: **FullAWSAccess** (inherited from Root and also attached directly) and **scs-lab-deny-regions** (attached directly).
3. Choose the **Security** OU and open its **Policies** tab. It shows only **FullAWSAccess**, because the deny policy was attached to Sandbox, not to Root.
4. Choose your management account and open its **Policies** tab. Note what is attached, then read the next step.

Any account you move into Sandbox later would get the effective permissions of **FullAWSAccess minus the Region deny**: its users could do nothing outside us-east-1 except the global services.

## Step 7: Explain the management account

Write one sentence in your notes. A good answer: "SCPs never apply to the management account, so even if this SCP were attached to Root, users and roles in my management account could still work in any Region."

This is also why you don't run workloads in the management account: no SCP can limit them there.

## CLI fallback (CloudShell, us-east-1)

If you prefer the CLI, these commands do steps 1 to 5. Replace the example IDs with the ones each command returns.

```bash
aws organizations create-organization --feature-set ALL
ROOT=$(aws organizations list-roots --query 'Roots[0].Id' --output text)
echo $ROOT

aws organizations create-organizational-unit --parent-id $ROOT --name Security
aws organizations create-organizational-unit --parent-id $ROOT --name Sandbox
aws organizations enable-policy-type --root-id $ROOT --policy-type SERVICE_CONTROL_POLICY
```

Save the JSON from step 4 as `deny-regions.json`, then:

```bash
aws organizations create-policy --name scs-lab-deny-regions --type SERVICE_CONTROL_POLICY --description "Deny actions outside us-east-1 except global services" --content file://deny-regions.json
aws organizations attach-policy --policy-id p-examplepolicy --target-id ou-abcd-sandboxou
aws organizations list-targets-for-policy --policy-id p-examplepolicy
aws organizations list-policies-for-target --target-id ou-abcd-sandboxou --filter SERVICE_CONTROL_POLICY
```

Expected output: `create-organization` returns JSON with the organization ID (`o-...`) and your account as the management account. `create-policy` returns a `PolicySummary` with the policy ID (`p-...`). `list-targets-for-policy` shows one target of type `ORGANIZATIONAL_UNIT` named `Sandbox`, and `list-policies-for-target` lists `FullAWSAccess` and `scs-lab-deny-regions`.

## Check your work

- **AWS accounts** shows Root with two OUs, **Security** and **Sandbox**.
- The **scs-lab-deny-regions** SCP's **Targets** tab lists **Sandbox**.
- You can explain in one sentence why the SCP does not affect your management account: SCPs never apply to the management account.

## Clean up

1. **Detach the SCP**: open **Policies > Service control policies > scs-lab-deny-regions > Targets**, select **Sandbox** and choose **Detach**.
2. **Delete the SCP**: on the same policy page, choose **Delete** and type the policy name to confirm.
3. **Delete both OUs**: on **AWS accounts**, select **Sandbox**, choose **Actions > Organizational unit > Delete**, and confirm. Repeat for **Security**. An OU must be empty to be deleted.
4. **Optional**: if you don't want to keep the organization, go to **Organizations > Settings** and choose **Delete organization** while it has no member accounts. Your account becomes a standalone account again.

CLI equivalents:

```bash
aws organizations detach-policy --policy-id p-examplepolicy --target-id ou-abcd-sandboxou
aws organizations delete-policy --policy-id p-examplepolicy
aws organizations delete-organizational-unit --organizational-unit-id ou-abcd-sandboxou
aws organizations delete-organizational-unit --organizational-unit-id ou-abcd-securityou
aws organizations delete-organization
```
