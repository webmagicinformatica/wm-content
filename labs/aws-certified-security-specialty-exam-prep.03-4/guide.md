# Lab: Attribute-based access control with session tags and resource tags

**Goal:** write **one** IAM policy that gives each developer access only to their own project's configuration, by comparing a tag on the **session** (`aws:PrincipalTag/project`) with a tag on the **resource** (`aws:ResourceTag/project`). Pass the tag as a **session tag** when assuming the role, prove that one project can't read another's data, then add a new parameter and see the right person get access without changing any policy. That is the point of ABAC.

**Where and cost:** your own AWS account, in AWS CloudShell and the IAM console, Region us-east-1. About 20 minutes. IAM, STS and Parameter Store standard parameters are free, so the lab costs nothing.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell**. Use one CloudShell tab for the whole lab.

## Part 1: Tagged resources for two projects

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
aws ssm put-parameter --name /scs-lab/alpha/db-host --type String --value alpha-db.internal.example \
  --tags Key=project,Value=alpha --query Version --output text
aws ssm put-parameter --name /scs-lab/beta/db-host --type String --value beta-db.internal.example \
  --tags Key=project,Value=beta --query Version --output text
```

Each parameter carries the tag `project`, with the value `alpha` or `beta`.

## Part 2: One role, one policy for every project

```bash
cat > trust.json <<EOF
{"Version": "2012-10-17", "Statement": [{
  "Effect": "Allow",
  "Principal": {"AWS": "arn:aws:iam::$ACCOUNT_ID:root"},
  "Action": ["sts:AssumeRole", "sts:TagSession"],
  "Condition": {"StringEquals": {"aws:RequestTag/project": ["alpha", "beta"]},
                "ForAllValues:StringEquals": {"aws:TagKeys": ["project"]}}
}]}
EOF
cat > abac.json <<'EOF'
{"Version": "2012-10-17", "Statement": [
  {"Sid": "ReadOwnProject", "Effect": "Allow", "Action": ["ssm:GetParameter", "ssm:GetParameters"],
   "Resource": "*",
   "Condition": {"StringEquals": {"aws:ResourceTag/project": "${aws:PrincipalTag/project}"}}},
  {"Sid": "NoRetagging", "Effect": "Deny", "Action": ["ssm:AddTagsToResource", "ssm:RemoveTagsFromResource"], "Resource": "*"}
]}
EOF
ROLE_ARN=$(aws iam create-role --role-name scs-lab-developer --assume-role-policy-document file://trust.json \
  --query Role.Arn --output text)
aws iam put-role-policy --role-name scs-lab-developer --policy-name abac-parameters --policy-document file://abac.json
sleep 10
```

How it works:

- The **trust policy** allows `sts:TagSession`, so the caller can attach tags when assuming the role. The conditions accept only the tag key `project`, with the values `alpha` or `beta`.
- The **permissions policy** allows reading a parameter only when the parameter's `project` tag **equals** the session's `project` tag. `${aws:PrincipalTag/project}` is a policy variable, filled in for each request.
- The **deny** stops developers from changing tags. This role has no tagging permission anyway, but if it ever gets broader write permissions (for example from a managed policy), a developer could retag another project's parameter and give themselves access. The explicit deny protects the tags whatever else is attached. Protecting the tags is essential for ABAC.

In a company, the `project` tag usually comes from the identity provider: IAM Identity Center or SAML passes it as a session tag when the person signs in, so nobody chooses their own.

## Part 3: Be a developer on project alpha

```bash
as_project() {
  creds=$(aws sts assume-role --role-arn $ROLE_ARN --role-session-name dev-$1 \
    --tags Key=project,Value=$1 --query 'Credentials.[AccessKeyId,SecretAccessKey,SessionToken]' --output text) \
    || { echo "assume-role failed for project $1"; return 1; }
  read AK SK ST <<< "$creds"
  AWS_ACCESS_KEY_ID=$AK AWS_SECRET_ACCESS_KEY=$SK AWS_SESSION_TOKEN=$ST "${@:2}"
}
as_project alpha aws ssm get-parameter --name /scs-lab/alpha/db-host --query Parameter.Value --output text
as_project alpha aws ssm get-parameter --name /scs-lab/beta/db-host --query Parameter.Value --output text
as_project alpha aws ssm add-tags-to-resource --resource-type Parameter --resource-id /scs-lab/beta/db-host \
  --tags Key=project,Value=alpha
```

`as_project` assumes the role with a session tag and runs one command with those credentials only; your own shell keeps your admin identity. If `assume-role` fails, the function stops instead of running the command: otherwise the CLI would quietly fall back to your admin credentials, and every test would seem to pass. The results:

1. `alpha-db.internal.example`: the tags match.
2. `AccessDeniedException ... is not authorized to perform: ssm:GetParameter on resource: ...beta/db-host`: the tags don't match.
3. `AccessDeniedException` with an **explicit deny**: retagging is blocked.

Now as project beta:

```bash
as_project beta aws ssm get-parameter --name /scs-lab/beta/db-host --query Parameter.Value --output text
as_project gamma aws ssm get-parameter --name /scs-lab/beta/db-host --query Parameter.Value --output text
```

Beta reads its own parameter. `gamma` can't even assume the role: the trust policy only accepts `alpha` and `beta`, so the `assume-role` call fails with `AccessDenied`, and the function prints `assume-role failed for project gamma` and doesn't run the command.

## Part 4: A new resource, no policy change

The alpha team adds a parameter. Only the tag matters:

```bash
aws ssm put-parameter --name /scs-lab/alpha/cache-host --type String --value alpha-cache.internal.example \
  --tags Key=project,Value=alpha --query Version --output text
as_project alpha aws ssm get-parameter --name /scs-lab/alpha/cache-host --query Parameter.Value --output text
as_project beta aws ssm get-parameter --name /scs-lab/alpha/cache-host --query Parameter.Value --output text 2>&1 | tail -1
```

Alpha can read the new parameter, and beta can't, and you didn't touch IAM. With **RBAC** (role-based access control), you'd write a policy listing each project's resource ARNs, and update it for every new resource or project. With **ABAC**, the policy stays the same; you manage tags instead.

Open **IAM**, **Roles**, `scs-lab-developer`, **Permissions**, and choose the policy `abac-parameters` to read the condition in the console. Then open **CloudTrail**, **Event history**, filter on **Event name** `AssumeRole`, and open one of your calls: `requestParameters` shows the session tag `project`.

## Check your work

- The alpha session read `/scs-lab/alpha/db-host` and was denied `/scs-lab/beta/db-host`.
- Retagging was explicitly denied, and a `gamma` session couldn't be created.
- The new alpha parameter was readable by alpha and not by beta, with no policy change.

## Clean up

```bash
aws ssm delete-parameters --names /scs-lab/alpha/db-host /scs-lab/beta/db-host /scs-lab/alpha/cache-host \
  --query 'DeletedParameters' --output text
aws iam delete-role-policy --role-name scs-lab-developer --policy-name abac-parameters
aws iam delete-role --role-name scs-lab-developer
rm -f trust.json abac.json
```

## Troubleshooting

- **`assume-role` fails for alpha with `AccessDenied`**: the role is a few seconds old, or the trust policy is missing `sts:TagSession`; wait 10 seconds and try again.
- **Alpha is denied its own parameter**: check the parameter's tag with `aws ssm list-tags-for-resource --resource-type Parameter --resource-id /scs-lab/alpha/db-host`; the key and value must match exactly (tags are case sensitive).
- **`as_project: command not found`**: the function is lost when CloudShell restarts; paste its definition from Part 3 again, and set `ROLE_ARN` with `ROLE_ARN=$(aws iam get-role --role-name scs-lab-developer --query Role.Arn --output text)`.
