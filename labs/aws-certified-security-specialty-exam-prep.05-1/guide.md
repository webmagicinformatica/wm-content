# Lab: Check a template with cfn-lint and CloudFormation Guard before deploying

**Goal**: check a CloudFormation template twice before it reaches AWS: once with cfn-lint for template mistakes, and once with CloudFormation Guard for your own security rule. You will watch Guard fail an unsafe S3 bucket, fix the template until it passes, deploy it, and confirm the settings in the console.

**Where and cost**: your own AWS account, in the AWS console and AWS CloudShell in your browser, Region **us-east-1** (N. Virginia). About 20 minutes. CloudShell, CloudFormation and an empty S3 bucket cost nothing or a fraction of a cent; you delete everything at the end.

**Before you start**

- Sign in as an IAM user or role that can use CloudShell, CloudFormation and S3 (administrator access is simplest in a lab account).
- Select **US East (N. Virginia) us-east-1** in the Region menu at the top right.
- Open CloudShell from the icon in the top navigation bar (or search for **CloudShell**). Wait for the prompt.

## Step 1: Install cfn-lint and cfn-guard

1. In CloudShell, make a working folder and install cfn-lint for your user:

```bash
mkdir -p ~/guard-lab && cd ~/guard-lab
pip install --user cfn-lint
export PATH=$HOME/.local/bin:$PATH
cfn-lint --version
```

Expected output: pip reports that cfn-lint was installed, and the last command prints a version number.

2. Install CloudFormation Guard with the install script from the Guard documentation, then add it to your path:

```bash
curl --proto '=https' --tlsv1.2 -sSf https://raw.githubusercontent.com/aws-cloudformation/cloudformation-guard/main/install-guard.sh | sh
export PATH=$HOME/.guard/bin:$PATH
cfn-guard --version
```

Expected output: the script downloads the latest release into `~/.guard/bin`, and `cfn-guard --version` prints a version number. If the script address has changed, use the install command shown in the current CloudFormation Guard documentation.

The two `export` lines last only for this CloudShell session. If CloudShell restarts, run them again.

## Step 2: Write an unsafe template

Create `bucket.yaml` with a bucket that has no encryption setting and no public access block:

```bash
cat > bucket.yaml <<'EOF'
AWSTemplateFormatVersion: "2010-09-09"
Description: Guard lab bucket, first version
Resources:
  LabBucket:
    Type: AWS::S3::Bucket
Outputs:
  BucketName:
    Value: !Ref LabBucket
EOF
```

(If you prefer the console, use **Actions > Upload file** in CloudShell to upload a file you wrote locally.)

## Step 3: Run cfn-lint

```bash
cfn-lint bucket.yaml
echo "exit code: $?"
```

Expected output: no messages and `exit code: 0`. The template is valid CloudFormation. cfn-lint checks for mistakes such as misspelt properties, not for your security rules, which is why you need Guard as well.

## Step 4: Write the Guard rule

Create `s3.guard`. The rule selects every S3 bucket in the template and requires an encryption setting and all four public access block settings set to true:

```bash
cat > s3.guard <<'EOF'
let buckets = Resources.*[ Type == 'AWS::S3::Bucket' ]

rule s3_encrypted_and_private when %buckets not empty {
  %buckets.Properties.BucketEncryption exists
  %buckets.Properties.PublicAccessBlockConfiguration.BlockPublicAcls == true
  %buckets.Properties.PublicAccessBlockConfiguration.BlockPublicPolicy == true
  %buckets.Properties.PublicAccessBlockConfiguration.IgnorePublicAcls == true
  %buckets.Properties.PublicAccessBlockConfiguration.RestrictPublicBuckets == true
}
EOF
```

Note: Amazon S3 already encrypts new objects by default. This rule asks for the setting to be written in the template, so reviewers can see it and a team can choose a KMS key later.

## Step 5: Validate, see the failure, fix and validate again

1. Run Guard against the unsafe template:

```bash
cfn-guard validate --data bucket.yaml --rules s3.guard
echo "exit code: $?"
```

Expected output: the rule `s3_encrypted_and_private` is reported as **FAIL**, with details naming the missing `BucketEncryption` and `PublicAccessBlockConfiguration` properties of `LabBucket`, and a non-zero exit code. In a pipeline, that exit code would stop the deployment.

2. Replace the template with a fixed version:

```bash
cat > bucket.yaml <<'EOF'
AWSTemplateFormatVersion: "2010-09-09"
Description: Guard lab bucket, fixed version
Resources:
  LabBucket:
    Type: AWS::S3::Bucket
    Properties:
      BucketEncryption:
        ServerSideEncryptionConfiguration:
          - ServerSideEncryptionByDefault:
              SSEAlgorithm: AES256
      PublicAccessBlockConfiguration:
        BlockPublicAcls: true
        BlockPublicPolicy: true
        IgnorePublicAcls: true
        RestrictPublicBuckets: true
Outputs:
  BucketName:
    Value: !Ref LabBucket
EOF
```

3. Check it with both tools:

```bash
cfn-lint bucket.yaml
cfn-guard validate --data bucket.yaml --rules s3.guard
echo "exit code: $?"
```

Expected output: cfn-lint prints nothing, Guard reports the rule as **PASS**, and the exit code is 0. If Guard still fails, compare the indentation of your template with the block above; YAML is sensitive to spaces.

## Step 6: Deploy and confirm

1. Deploy the passing template:

```bash
aws cloudformation deploy --template-file bucket.yaml --stack-name scs-lab-guard
```

Expected output: `Waiting for changeset to be created..`, then `Successfully created/updated stack - scs-lab-guard`.

2. Read the generated bucket name and check its settings:

```bash
BUCKET=$(aws cloudformation describe-stacks --stack-name scs-lab-guard --query "Stacks[0].Outputs[?OutputKey=='BucketName'].OutputValue" --output text)
echo $BUCKET
aws s3api get-bucket-encryption --bucket $BUCKET
aws s3api get-public-access-block --bucket $BUCKET
```

Expected output: the encryption JSON shows `"SSEAlgorithm": "AES256"`, and the public access block JSON shows `BlockPublicAcls`, `IgnorePublicAcls`, `BlockPublicPolicy` and `RestrictPublicBuckets` all set to `true`.

3. Confirm in the console:
   - **CloudFormation > Stacks > scs-lab-guard**: status **CREATE_COMPLETE**; the **Resources** tab lists `LabBucket`.
   - **S3 > Buckets >** your bucket (its name starts with `scs-lab-guard-labbucket`) **> Properties > Default encryption**: server-side encryption with Amazon S3 managed keys (SSE-S3).
   - **Permissions > Block public access (bucket settings)**: **On**, with all four settings on.

## Check your work

- `cfn-guard validate` reported **FAIL** for the first template and **PASS** for the fixed one.
- The deployed bucket shows default encryption and all four public access block settings on, in the CLI output and in the S3 console.

## Clean up

1. Delete the stack, which deletes its bucket. The bucket is empty, so it can be deleted (if you added objects, empty it first in the S3 console with **Empty**):

```bash
aws cloudformation delete-stack --stack-name scs-lab-guard
aws cloudformation wait stack-delete-complete --stack-name scs-lab-guard
```

Expected output: the wait command returns with no output when the stack is gone. In the console, the stack disappears from **CloudFormation > Stacks** (or shows **DELETE_COMPLETE** with the **Deleted** filter).

2. Optionally remove the local files: `rm -r ~/guard-lab`. You can also remove the tools with `pip uninstall cfn-lint` and `rm -r ~/.guard` if you don't plan to use them again.
