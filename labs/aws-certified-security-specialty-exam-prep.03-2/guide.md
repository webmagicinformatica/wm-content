# Lab: Find external access and validate policies with IAM Access Analyzer

**Goal:** create an external access analyzer, watch it report a role that another account can assume, archive the finding as expected, see it resolve when the role is gone, and use policy validation to catch a wildcard policy.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 15 minutes. External access analysis is offered at no additional charge; IAM and CloudShell have no charge. Don't create an unused access analyzer or run custom policy checks here, because those are paid features.

**Before you start:** continue in the same account and Region (us-east-1) as the previous lab, signed in as your admin user. Open AWS CloudShell and set your account ID again:

```bash
export ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
```

Console names for Access Analyzer change from time to time. If a label below differs slightly, look for the closest match.

## 1. Create an external access analyzer

1. Open the IAM console. In the left navigation, under **Access Analyzer**, choose **Analyzer settings** (or **Analyzers**), then **Create analyzer**.
2. Analysis type: **External access analysis**.
3. Name: `scs-lab-analyzer`.
4. Zone of trust: **Current account**.
5. Choose **Create analyzer**. The first scan starts straight away.

CLI fallback:

```bash
aws accessanalyzer create-analyzer --analyzer-name scs-lab-analyzer --type ACCOUNT --region us-east-1
export ANALYZER_ARN=$(aws accessanalyzer get-analyzer --analyzer-name scs-lab-analyzer \
  --query analyzer.arn --output text)
echo $ANALYZER_ARN
```

If you created the analyzer in the console, still run the second command so `ANALYZER_ARN` is set. The ARN ends in `analyzer/scs-lab-analyzer`.

## 2. Create a role that another account can assume

`111122223333` is an example account ID that AWS uses in its documentation. It isn't yours, which is exactly what the analyzer should notice.

1. In IAM, choose **Roles > Create role**.
2. Trusted entity type: **AWS account**. Choose **Another AWS account** and enter Account ID `111122223333`. Leave **Require external ID** unticked.
3. Choose **Next**, add no permissions, choose **Next**.
4. Role name: `scs-lab-external-role`. Choose **Create role**.

CLI fallback:

```bash
cat > ext-trust.json <<'EOF'
{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"AWS":"arn:aws:iam::111122223333:root"},"Action":"sts:AssumeRole"}]}
EOF
aws iam create-role --role-name scs-lab-external-role --assume-role-policy-document file://ext-trust.json
```

Now wait for the finding. It usually appears within a few minutes, but it can take longer. Check from CloudShell:

```bash
aws accessanalyzer list-findings --analyzer-arn $ANALYZER_ARN \
  --filter '{"resourceType": {"eq": ["AWS::IAM::Role"]}, "status": {"eq": ["ACTIVE"]}}' \
  --query 'findings[].[id,resource,status]' --output table
```

Expected: a row whose resource is the ARN of `scs-lab-external-role`, with status `ACTIVE`. An empty table means the scan hasn't finished; wait a minute and run it again.

## 3. Read the finding, archive it, then resolve it

1. In the console, open **Access Analyzer > Findings** (choose `scs-lab-analyzer` if asked) and open the finding for `scs-lab-external-role`.
2. Read it. The **external principal** is the AWS account `111122223333`, the access is `sts:AssumeRole`, and there is **no condition**. In a real account you would now ask: is this partner expected, and should the trust policy require an external ID?
3. Treat it as expected and archive it with a rule, so future findings like it are archived too:

```bash
aws accessanalyzer create-archive-rule --analyzer-name scs-lab-analyzer \
  --rule-name scs-lab-expected-partner \
  --filter '{"principal.AWS": {"eq": ["111122223333"]}, "resourceType": {"eq": ["AWS::IAM::Role"]}}'
aws accessanalyzer apply-archive-rule --analyzer-arn $ANALYZER_ARN --rule-name scs-lab-expected-partner
```

A new rule archives new findings; `apply-archive-rule` also archives the findings that already exist. In the console, the rule appears under the analyzer's **Archive rules**, and the finding moves from the **Active** filter to **Archived**.

4. Delete the role:

```bash
aws iam delete-role --role-name scs-lab-external-role
```

5. Ask the analyzer to check the role's ARN again (or choose **Rescan** on the finding page):

```bash
aws accessanalyzer start-resource-scan --analyzer-arn $ANALYZER_ARN \
  --resource-arn arn:aws:iam::${ACCOUNT_ID}:role/scs-lab-external-role
```

6. After a minute or two, list the finding again with the status filter set to `RESOLVED`:

```bash
aws accessanalyzer list-findings --analyzer-arn $ANALYZER_ARN \
  --filter '{"resourceType": {"eq": ["AWS::IAM::Role"]}, "status": {"eq": ["RESOLVED"]}}' \
  --query 'findings[].[resource,status]' --output table
```

Expected: the role's ARN with status `RESOLVED`. The access no longer exists, so there is nothing left to review.

## 4. Catch a wildcard policy in the policy editor

1. In IAM, choose **Policies > Create policy** and switch the editor to **JSON**.
2. Replace the text with:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "*",
      "Resource": "*"
    }
  ]
}
```

3. Look at the policy validation panel under the editor. It groups findings as **Security**, **Errors**, **Warnings** and **Suggestions**. Expect at least one **security warning**, typically about passing roles (`iam:PassRole`) with a wildcard. Open it to read the explanation and the link to the documentation.
4. Choose **Cancel**. Don't create this policy.

## 5. Validate the same policy from CloudShell

```bash
cat > wide.json <<'EOF'
{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"*","Resource":"*"}]}
EOF
aws accessanalyzer validate-policy --policy-type IDENTITY_POLICY \
  --policy-document file://wide.json \
  --query 'findings[].[findingType,issueCode]' --output table
```

Expected: a table with at least one row of type `SECURITY_WARNING`, matching what the console showed. Issue code names can change over time; what matters is that the check flags the wildcard. This is the same check you can run in a CI/CD pipeline before a policy is deployed.

## Check your work

- The analyzer showed an active finding for `scs-lab-external-role`, with external principal `111122223333`.
- After you archived it and deleted the role, the finding showed as **Resolved**.
- Policy validation flagged the `"Action": "*"`, `"Resource": "*"` policy with a security warning, in the console and from `validate-policy`.

## Clean up

```bash
aws accessanalyzer delete-archive-rule --analyzer-name scs-lab-analyzer --rule-name scs-lab-expected-partner
aws iam delete-role --role-name scs-lab-external-role 2>/dev/null || echo "role already deleted"
aws accessanalyzer delete-analyzer --analyzer-name scs-lab-analyzer
rm -f ext-trust.json wide.json
unset ANALYZER_ARN
```

The commands print nothing on success (the second prints "role already deleted" if you removed it in step 3). An external access analyzer is free, so you may keep it instead; in that case skip the `delete-analyzer` command. Nothing from this lab is needed later.
