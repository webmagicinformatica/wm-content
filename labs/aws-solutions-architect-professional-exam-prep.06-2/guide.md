# Lab: An ECS service on Fargate and Fargate Spot with a capacity provider strategy and target tracking

## Goal

Run a small web service on Amazon ECS with a **capacity provider strategy** that keeps a base of On-Demand Fargate tasks and puts the rest on **Fargate Spot**, then attach **Service Auto Scaling** with a target tracking policy and see the alarms it creates.

## Where and cost

- Your own AWS account: AWS CloudShell and the ECS console in us-east-1, using the default VPC.
- About 35 minutes.
- Cost: under US$0.10. Two or three tasks of 0.25 vCPU and 0.5 GB for under an hour (about US$0.01 an hour each on Fargate, less on Fargate Spot) plus US$0.005 an hour for each task's public IPv4 address. No load balancer is used. Delete the service at the end.

## Before you start

- Watch the lessons "Containers on AWS: Amazon ECR, Amazon ECS, Amazon EKS and AWS Fargate" and "Scaling containers and serverless: ECS capacity providers, Karpenter, Lambda concurrency and DynamoDB auto scaling".
- Sign in as your admin identity in **us-east-1** and open CloudShell.
- You need the default VPC. Check with `aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text`. If it prints `None`, run `aws ec2 create-default-vpc`.

## Step 1: A cluster with a default capacity provider strategy

```bash
aws ecs create-cluster --cluster-name sap-ecs \
  --capacity-providers FARGATE FARGATE_SPOT \
  --default-capacity-provider-strategy capacityProvider=FARGATE,base=1,weight=1 capacityProvider=FARGATE_SPOT,weight=3 \
  --query 'cluster.[clusterName,status]' --output text
```

Output: `sap-ecs ACTIVE`. The strategy means: the first task always runs on Fargate (On-Demand), because `base=1`; after that, tasks are split 1 to 3 between Fargate and Fargate Spot. Spot tasks can be stopped with a two-minute warning when AWS needs the capacity back, so the base keeps the service alive if all Spot tasks go.

## Step 2: A task definition

```bash
cat > taskdef.json <<'JSON'
{"family":"sap-web","networkMode":"awsvpc","requiresCompatibilities":["FARGATE"],
 "cpu":"256","memory":"512",
 "runtimePlatform":{"cpuArchitecture":"X86_64","operatingSystemFamily":"LINUX"},
 "containerDefinitions":[{"name":"web","image":"public.ecr.aws/nginx/nginx:stable-alpine",
   "essential":true,"portMappings":[{"containerPort":80,"protocol":"tcp"}]}]}
JSON
aws ecs register-task-definition --cli-input-json file://taskdef.json --query 'taskDefinition.taskDefinitionArn' --output text
```

The ARN ends in `task-definition/sap-web:1`. The image is public on Amazon ECR Public, so no execution role is needed to pull it.

## Step 3: A service of four tasks

```bash
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)
SUBNETS=$(aws ec2 describe-subnets --filters Name=vpc-id,Values=$VPC Name=default-for-az,Values=true \
  --query 'Subnets[0:3].SubnetId' --output text | tr '\t' ',')
SG=$(aws ec2 create-security-group --group-name sap-ecs-web --description "HTTP for the ECS lab" \
  --vpc-id $VPC --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 80 --cidr 0.0.0.0/0 >/dev/null
aws ecs create-service --cluster sap-ecs --service-name sap-web --task-definition sap-web \
  --desired-count 4 \
  --network-configuration "awsvpcConfiguration={subnets=[$SUBNETS],securityGroups=[$SG],assignPublicIp=ENABLED}" \
  --query 'service.[serviceName,status]' --output text
```

The service uses the cluster's default strategy because `create-service` names no launch type or strategy. Wait about a minute, then see where each task landed:

```bash
aws ecs wait services-stable --cluster sap-ecs --services sap-web
TASKS=$(aws ecs list-tasks --cluster sap-ecs --service-name sap-web --query taskArns --output text)
aws ecs describe-tasks --cluster sap-ecs --tasks $TASKS \
  --query 'tasks[].[capacityProviderName,lastStatus,availabilityZone]' --output table
```

You see four `RUNNING` tasks: one on `FARGATE` (the base), and the other three split by weight, typically all three on `FARGATE_SPOT`, spread across Availability Zones.

## Step 4: Reach one task

```bash
ENI=$(aws ecs describe-tasks --cluster sap-ecs --tasks $(echo $TASKS | cut -d' ' -f1) \
  --query "tasks[0].attachments[0].details[?name=='networkInterfaceId'].value" --output text)
IP=$(aws ec2 describe-network-interfaces --network-interface-ids $ENI \
  --query 'NetworkInterfaces[0].Association.PublicIp' --output text)
curl -s http://$IP | grep -o '<title>.*</title>'
```

Output: `<title>Welcome to nginx!</title>`. In production the tasks would sit in private subnets behind an Application Load Balancer; this lab gives them public IPs only to avoid the load balancer's hourly cost.

## Step 5: Add target tracking auto scaling

```bash
aws application-autoscaling register-scalable-target --service-namespace ecs \
  --resource-id service/sap-ecs/sap-web --scalable-dimension ecs:service:DesiredCount \
  --min-capacity 2 --max-capacity 6
aws application-autoscaling put-scaling-policy --service-namespace ecs \
  --resource-id service/sap-ecs/sap-web --scalable-dimension ecs:service:DesiredCount \
  --policy-name sap-cpu50 --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration \
  '{"TargetValue":50,"PredefinedMetricSpecification":{"PredefinedMetricType":"ECSServiceAverageCPUUtilization"},"ScaleInCooldown":60,"ScaleOutCooldown":60}' \
  --query 'Alarms[].AlarmName' --output text
```

The second command prints two CloudWatch alarm names starting with `TargetTracking-service/sap-ecs/sap-web-AlarmHigh-` and `...-AlarmLow-`. Target tracking creates and owns these alarms; do not edit them.

In the console, open **Amazon Elastic Container Service > Clusters > sap-ecs > Services > sap-web**. The **Configuration and networking** tab (or the **Service auto scaling** section) shows min 2, max 6 and the policy `sap-cpu50`. Idle nginx tasks use almost no CPU, so after the low alarm has been in alarm for about 15 minutes the service scales in towards the minimum of 2. You can watch the **Events** tab, but you do not need to wait for it.

## Check your work

- The cluster has a default strategy with `base=1` on `FARGATE` and weights 1:3 with `FARGATE_SPOT`.
- The tasks ran on both capacity providers, and one answered with the nginx welcome page.
- The service has a target tracking policy and two `TargetTracking-...` alarms.

## Clean up

In the same CloudShell tab:

```bash
aws application-autoscaling deregister-scalable-target --service-namespace ecs \
  --resource-id service/sap-ecs/sap-web --scalable-dimension ecs:service:DesiredCount
aws ecs delete-service --cluster sap-ecs --service sap-web --force --query service.status --output text
aws ecs wait services-inactive --cluster sap-ecs --services sap-web
aws ecs delete-cluster --cluster sap-ecs --query cluster.status --output text
aws ecs deregister-task-definition --task-definition sap-web:1 --query taskDefinition.status --output text
aws ecs delete-task-definitions --task-definitions sap-web:1 --query 'taskDefinitions[].status' --output text
sleep 30; aws ec2 delete-security-group --group-id $SG
```

Deregistering the scalable target deletes the policy and its alarms. If the security group is still in use, the task network interfaces are being removed: wait a minute and run the last command again.

## Troubleshooting

- **Tasks stop with `CannotPullContainerError`:** the subnet has no route to the internet or `assignPublicIp` was not `ENABLED`. Default VPC subnets have both.
- **`InvalidParameterException` about the capacity provider strategy:** remove `--launch-type` if you added one; a service uses either a launch type or a strategy, not both.
- **No task on `FARGATE_SPOT`:** Spot capacity was short at that moment; ECS keeps trying and places the tasks when it can. The base task on `FARGATE` still runs.
- **`curl` times out:** check that the security group allows port 80 and that you used the public IP, not the private one.
