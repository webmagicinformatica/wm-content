# AWS CloudFormation for developers: templates, parameters, outputs, change sets and rollback

A developer changes one property on a database table in a template and deploys. CloudFormation replaces the table, and the data is gone. Nothing was wrong with the template's syntax. The developer just didn't look at what the update would do. AWS CloudFormation is predictable once you know how to read a template, preview a change and follow a failure.

## Template sections

```yaml
Parameters:
  Stage: { Type: String, AllowedValues: [dev, prod] }
Mappings:
  Sizes: { dev: { Mem: 256 }, prod: { Mem: 1024 } }
Conditions:
  IsProd: !Equals [!Ref Stage, prod]
Resources:
  Bucket:
    Type: AWS::S3::Bucket
    DeletionPolicy: Retain
Outputs:
  BucketName:
    Value: !Ref Bucket
    Export: { Name: !Sub "${Stage}-bucket" }
```

- **Parameters** take input at deploy time; **Mappings** are lookup tables; **Conditions** create resources or set properties only in some cases.
- **Resources** is the only required section. **Outputs** return values, and an **Export** shares a value with other stacks.

Intrinsic functions you'll use daily:

- `!Ref` returns a parameter's value or a resource's main identifier (a bucket name, a function name);
- `!GetAtt Resource.Attribute` returns another attribute (`Function.Arn`);
- `!Sub "arn:aws:s3:::${Bucket}/*"` substitutes values into a string; `!Join` joins a list;
- `!ImportValue` reads another stack's export; `!FindInMap` reads a mapping.

## Change sets

A **change set** previews an update before you run it. For each resource it shows **Add**, **Modify** or **Remove**, and for modifications whether **Replacement** is True, False or Conditional. Changing some properties (a table's key schema, a bucket's name) needs a replacement: a new resource is created and the old one deleted. Always read the change set before updating stateful resources.

## Protecting data

- **DeletionPolicy**: `Retain` keeps the resource when the stack deletes it; `Snapshot` takes a final snapshot (for supported databases and volumes); `Delete` is the default for most resources.
- **UpdateReplacePolicy**: the same choices, applied when an update replaces the resource.
- **Stack policies** block updates to named resources; **termination protection** blocks stack deletion.

## Sharing between stacks

- **Cross-stack references**: one stack exports a value, others import it. You can't delete or change an export while another stack imports it.
- **Nested stacks**: a parent stack creates child stacks from templates (`AWS::CloudFormation::Stack`), to reuse common pieces like a standard VPC or alarm set.

## When a deployment fails

By default, a failed create or update **rolls back** to the last working state. To find the cause, open **stack events** and read from the bottom up to the **first** `CREATE_FAILED` or `UPDATE_FAILED` row. Its **status reason** holds the real error, such as an IAM permission or a name that already exists; later failures are usually just "resource creation cancelled".

- **Rollback triggers** monitor CloudWatch alarms during and shortly after an update, and roll back if one fires.
- To debug a failed create, deploy with **rollback disabled** (`--disable-rollback`) so failed resources stay for inspection.
- If a rollback itself fails, the stack sits in `UPDATE_ROLLBACK_FAILED`. Fix the cause (for example, a resource changed outside CloudFormation), then run **continue-update-rollback**, skipping resources if needed.

## More tools

- **Drift detection** shows resources changed outside CloudFormation.
- `aws cloudformation package` uploads local code to S3 and rewrites the template; `aws cloudformation deploy` creates and runs a change set in one command.
- **Custom resources** run a Lambda function during stack operations for anything CloudFormation can't do natively. **Helper scripts** such as `cfn-init` and `cfn-signal` configure EC2 instances and report back.

## Worked example

An update fails with 6 events marked failed. Reading from the oldest, the first `CREATE_FAILED` is a Lambda function: "The role defined for the function cannot be assumed by Lambda". The role's trust policy named the wrong service. After fixing it, the developer creates a change set and sees the table marked **Replacement: True** because the key attribute was renamed by mistake; they revert that line and deploy safely.

## Try it

1. Write a template with a `Stage` parameter and one S3 bucket with `DeletionPolicy: Retain`, and an output with the bucket name.
2. Deploy it with `aws cloudformation deploy --stack-name dev-cfn --template-file t.yaml --parameter-overrides Stage=dev`.
3. Add a tag to the bucket, create a change set in the console and read it.
4. Clean up: delete the stack, then delete the retained bucket yourself.

## Exam tips

- Preview an update: **change set**. Keep data when a resource is deleted or replaced: **DeletionPolicy / UpdateReplacePolicy**.
- Find why a stack failed: the **first** failed event's status reason.
- Share values between stacks: **Export / ImportValue**. Reuse template pieces: **nested stacks**.
- Stuck in `UPDATE_ROLLBACK_FAILED`: fix the cause, then **continue-update-rollback**.

## Key terms

- **Intrinsic function**: a built-in function like Ref or GetAtt.
- **Change set**: a preview of an update.
- **Replacement**: creating a new resource and deleting the old one.
- **Rollback trigger**: an alarm that rolls back an update.
