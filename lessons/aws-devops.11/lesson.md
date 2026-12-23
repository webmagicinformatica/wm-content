# CloudFormation on instances: cfn-init, cfn-signal, creation policies, update policies and wait conditions

A CloudFormation stack reports `CREATE_COMPLETE` and the team moves on. Ten minutes later, users get errors: the instance exists, but the web server failed to install, and CloudFormation never knew. By default, a stack only knows that EC2 accepted the request to launch an instance, not that the software on it works. Helper scripts and policies close that gap.

## User data vs CloudFormation::Init

You can configure an instance with a **user data** script, but a long Bash script is hard to read and can't be re-applied safely. CloudFormation offers a declarative alternative: **`AWS::CloudFormation::Init` metadata** on the instance resource. It describes the desired state in sections:

- `packages` (yum, apt, rpm, python and others; on Amazon Linux 2023 the `yum` key works because yum maps to dnf), `groups`, `users`
- `sources` (download and unpack an archive), `files` (write files with content and permissions)
- `commands` (run in alphabetical order of their keys) and `services` (enable, start and restart on change)
- **configSets** to group configurations and run them in a chosen order

## The helper scripts

| Script | What it does |
|---|---|
| `cfn-init` | Reads the Init metadata and applies it to the instance |
| `cfn-signal` | Sends success or failure (an exit code) back to CloudFormation |
| `cfn-hup` | A daemon that watches the metadata and re-runs actions when it changes during a stack update |
| `cfn-get-metadata` | Prints the metadata for a resource |

They come preinstalled on Amazon Linux AMIs at `/opt/aws/bin/`; on other images you install the `aws-cfn-bootstrap` package.

```yaml
WebServer:
  Type: AWS::EC2::Instance
  Metadata:
    AWS::CloudFormation::Init:
      config:
        packages:
          yum:
            httpd: []
        services:
          systemd:
            httpd: {enabled: true, ensureRunning: true}
  CreationPolicy:
    ResourceSignal:
      Count: 1
      Timeout: PT10M
  Properties:
    ImageId: '{{resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64}}'
    InstanceType: t3.micro
    UserData:
      Fn::Base64: !Sub |
        #!/bin/bash
        /opt/aws/bin/cfn-init -v --stack ${AWS::StackName} --resource WebServer --region ${AWS::Region}
        /opt/aws/bin/cfn-signal -e $? --stack ${AWS::StackName} --resource WebServer --region ${AWS::Region}
```

## Creation policies and wait conditions

A **CreationPolicy** with a `ResourceSignal` makes CloudFormation wait for a number of success signals within a timeout before it marks the resource complete. If a failure signal arrives, or the timeout passes with too few signals, the resource fails and the stack rolls back. For an Auto Scaling group, the count is usually the desired number of instances.

A **WaitCondition** with a **WaitConditionHandle** does the same for something outside the stack's resources, such as an external process that calls the handle's presigned URL. For instances and Auto Scaling groups, AWS recommends a CreationPolicy instead.

## Update policies for Auto Scaling groups

When a stack update changes an Auto Scaling group's launch template, the **UpdatePolicy** decides how instances are replaced:

- **AutoScalingRollingUpdate**: replaces instances in batches. Key settings are `MinInstancesInService`, `MaxBatchSize`, `PauseTime` and `WaitOnResourceSignals` (wait for each new instance's `cfn-signal`).
- **AutoScalingReplacingUpdate**: creates a whole new Auto Scaling group, and with `WillReplace: true` keeps the old group until the new one is healthy. A failure rolls back to the old group.
- **AutoScalingScheduledAction**: stops the stack from resetting group sizes that scheduled actions have changed.

## Protecting data

- **DeletionPolicy** (`Retain`, `Snapshot`, `Delete`) decides what happens to a resource when it is removed from the stack or the stack is deleted. `Snapshot` works for resources such as EBS volumes and RDS instances.
- **UpdateReplacePolicy** decides the same when an update replaces a resource.

## Troubleshooting

- Read `/var/log/cfn-init.log`, `/var/log/cfn-init-cmd.log` and `/var/log/cloud-init-output.log` on the instance.
- A timeout with no signal often means the instance had no route to the CloudFormation endpoint, or the user data never called `cfn-signal`.
- To inspect a failed instance, create the stack with **rollback on failure turned off** (or use the preserve successfully provisioned resources option), then connect with Session Manager.

## Try it

1. Save the template above, add a security group that allows HTTP from your IP only, and create the stack.
2. Watch the events: the instance stays `CREATE_IN_PROGRESS` until its signal arrives.
3. Change the package name to one that doesn't exist and create a second stack; watch it fail on the signal and roll back.
4. Clean up: delete both stacks.

## Exam tips

- "Stack shows complete before the application is ready": add a **CreationPolicy** and call **cfn-signal** after **cfn-init**.
- "Re-apply configuration when metadata changes in an update": **cfn-hup**.
- "Replace instances in batches during a stack update and wait for each to be healthy": **AutoScalingRollingUpdate** with `WaitOnResourceSignals`.
- "Keep the database when the stack is deleted": **DeletionPolicy: Retain** or **Snapshot**.

## Key terms

- **Helper scripts**: cfn-init, cfn-signal, cfn-hup and cfn-get-metadata.
- **CreationPolicy**: tells CloudFormation to wait for success signals before a resource is complete.
- **UpdatePolicy**: tells CloudFormation how to update an Auto Scaling group.
- **DeletionPolicy**: what happens to a resource when it leaves the stack.
