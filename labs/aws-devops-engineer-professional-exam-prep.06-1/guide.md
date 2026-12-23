# Lab: Make a stack wait for a configured instance with cfn-init, cfn-signal and a creation policy

**Goal:** Write a CloudFormation template in which an EC2 instance configures itself with `cfn-init` and reports success or failure with `cfn-signal`, so the stack is only complete when the web server really works.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 35 minutes. Under US$0.05 for an hour of a t3.micro, or free if your account still has the EC2 free tier.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**. Your account needs its default VPC.
- Find your public IP address: open `https://checkip.amazonaws.com` in a new browser tab and note it, for example `203.0.113.10`.

## Step 1: Write the template

In **CloudShell**, create `web.yaml`:

```bash
cat > web.yaml <<'YML'
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  LatestAmiId:
    Type: AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>
    Default: /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64
  MyIp:
    Type: String
    Description: Your IP address in CIDR form, for example 203.0.113.10/32
Resources:
  WebSg:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupDescription: HTTP from my IP only
      SecurityGroupIngress:
        - { IpProtocol: tcp, FromPort: 80, ToPort: 80, CidrIp: !Ref MyIp }
  SsmRole:
    Type: AWS::IAM::Role
    Properties:
      AssumeRolePolicyDocument:
        Version: "2012-10-17"
        Statement:
          - { Effect: Allow, Principal: { Service: ec2.amazonaws.com }, Action: sts:AssumeRole }
      ManagedPolicyArns:
        - arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
  SsmProfile:
    Type: AWS::IAM::InstanceProfile
    Properties:
      Roles: [!Ref SsmRole]
  Web:
    Type: AWS::EC2::Instance
    CreationPolicy:
      ResourceSignal:
        Count: 1
        Timeout: PT10M
    Metadata:
      AWS::CloudFormation::Init:
        config:
          packages:
            yum:
              httpd: []
          files:
            /var/www/html/index.html:
              content: "<h1>Configured by cfn-init</h1>"
              mode: "000644"
          commands:
            01_enable_httpd:
              command: systemctl enable --now httpd
    Properties:
      InstanceType: t3.micro
      ImageId: !Ref LatestAmiId
      IamInstanceProfile: !Ref SsmProfile
      SecurityGroupIds: [!GetAtt WebSg.GroupId]
      UserData:
        Fn::Base64: !Sub |
          #!/bin/bash
          dnf install -y aws-cfn-bootstrap
          /opt/aws/bin/cfn-init -v --stack ${AWS::StackName} --resource Web --region ${AWS::Region}
          /opt/aws/bin/cfn-signal -e $? --stack ${AWS::StackName} --resource Web --region ${AWS::Region}
Outputs:
  Url:
    Value: !Sub "http://${Web.PublicDnsName}"
YML
```

How the pieces fit:

- The `LatestAmiId` parameter reads the latest Amazon Linux 2023 AMI from the public SSM parameter, so you never hard-code an AMI ID.
- `AWS::CloudFormation::Init` holds the desired configuration. `cfn-init` runs its sections in a fixed order: packages, then files, then commands.
- `cfn-signal -e $?` sends the exit code of `cfn-init`: 0 means success, anything else is a failure signal.
- The `CreationPolicy` makes CloudFormation keep the instance in `CREATE_IN_PROGRESS` until it receives 1 success signal, or fail it after 10 minutes.

Download the file with **Actions > Download file**, path `web.yaml`.

## Step 2: Create the stack and watch the signal

1. Open **CloudFormation > Stacks > Create stack > With new resources (standard)**.
2. **Upload a template file**, choose `web.yaml`, **Next**.
3. Stack name `dop-web`, MyIp `203.0.113.10/32` (your own IP), **Next**.
4. Keep the defaults, tick **I acknowledge that AWS CloudFormation might create IAM resources**, then **Submit**.
5. Open the **Events** tab. `Web` stays in `CREATE_IN_PROGRESS` for a few minutes, then you see an event with status reason `Received SUCCESS signal with UniqueId i-...`, then `CREATE_COMPLETE`.
6. On the **Outputs** tab, open the `Url`. The page shows **Configured by cfn-init**.

## Step 3: Break the configuration

```bash
sed 's/httpd: \[\]/httpd-does-not-exist: []/' web.yaml > web-broken.yaml
aws cloudformation create-stack --stack-name dop-web-broken --template-body file://web-broken.yaml \
  --parameters ParameterKey=MyIp,ParameterValue=203.0.113.10/32 --capabilities CAPABILITY_IAM
```

Replace the IP with yours. In the console, watch the **Events** of `dop-web-broken`: `Web` reports `Received FAILURE signal with UniqueId i-...`, the stack goes to `CREATE_FAILED` and then `ROLLBACK_COMPLETE`. Without the creation policy, this stack would have reported success with a broken server.

## Step 4: Read the cfn-init log

1. Open **EC2 > Instances**, select the `dop-web` instance and choose **Connect**.
2. On the **Session Manager** tab choose **Connect**. If the tab says the instance is not ready, wait a minute and retry.
3. Run:

```bash
sudo tail -n 30 /var/log/cfn-init.log
sudo tail -n 20 /var/log/cfn-init-cmd.log
```

`cfn-init.log` lists each config step, ending with a line that the configuration completed. `cfn-init-cmd.log` holds the output of the `dnf` and `systemctl` commands, which is where you look first when a signal fails.

## Check your work

- `dop-web` reached `CREATE_COMPLETE` only after the SUCCESS signal event, and its URL serves the page.
- `dop-web-broken` shows a FAILURE signal and rolled back.
- You read the cfn-init logs on the instance.

## Clean up

```bash
aws cloudformation delete-stack --stack-name dop-web
aws cloudformation delete-stack --stack-name dop-web-broken
aws cloudformation wait stack-delete-complete --stack-name dop-web
```

Deleting the stacks removes the instance, security group, role and instance profile. Delete `web.yaml` from your computer if you like.
