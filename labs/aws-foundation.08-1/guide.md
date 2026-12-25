# Lab: Run a container on Amazon ECS with AWS Fargate

**Goal**: run the public nginx image as an Amazon ECS service on AWS Fargate, open it in your browser, read its logs in CloudWatch Logs, and scale it from one task to two.

**Where and cost**: your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell. About 35 minutes. Fargate tasks are charged by the second for the vCPU and memory they use while they run, and each task's public IPv4 address is charged by the hour. On the Free plan this comes out of your credits; otherwise it is a few cents for the lab (check the current AWS Fargate pricing page). Do the clean-up as soon as you finish.

**Before you start**

- Pick a Region near you and stay in it. You need the default VPC, which has a public subnet in each Availability Zone.

## Create the cluster

1. Open the **Amazon Elastic Container Service** console and choose **Clusters > Create cluster**.
2. Cluster name: `lab-cluster`. Under **Infrastructure**, choose **Fargate only**. Under **Monitoring**, make sure Container Insights is turned off (it adds CloudWatch charges). If a **Default namespace** field is offered and filled in, clear it; this lab needs no service discovery.
3. Choose **Create**. The cluster is ready in about a minute.

## Create the task definition

4. Choose **Task definitions > Create new task definition > Create new task definition**.
5. Set:
   - Task definition family: `lab-nginx`
   - Launch type: **AWS Fargate**
   - Operating system/Architecture: **Linux/X86_64**
   - Network mode: **awsvpc** (fixed for Fargate)
   - CPU: **.25 vCPU**; Memory: **.5 GB**
   - Task role: none
   - Task execution role: **Create new role** (the console names it `ecsTaskExecutionRole`; it lets ECS pull images and write logs)
6. Under **Container - 1**:
   - Name: `nginx`
   - Image URI: `public.ecr.aws/nginx/nginx:stable`
   - Essential container: **Yes**
   - Port mappings: Container port `80`, Protocol **TCP**, App protocol **HTTP**
7. Under **Logging**, keep **Use log collection** ticked with **Amazon CloudWatch**. The console fills in `awslogs-group` as `/ecs/lab-nginx` and creates the group on first start.
8. Choose **Create**. You now have revision `lab-nginx:1`.

## Create the service

9. Open **Clusters > lab-cluster**, then the **Services** tab, and choose **Create**.
10. Set:
    - Task definition family: `lab-nginx`, revision **LATEST**
    - Service name: `lab-nginx-svc`
    - Compute options: **Launch type**, Launch type **FARGATE**, Platform version **LATEST**
    - Service type: **Replica**; Desired tasks: `1`
11. Under **Networking**:
    - VPC: the default VPC; Subnets: keep the default VPC's subnets (they are public)
    - Security group: **Create a new security group**, name `lab-nginx-sg`, inbound rule Type **HTTP**, Source **Anywhere**
    - Public IP: **Turned on**
12. Leave load balancing off and choose **Create**. Deployment takes a minute or two.

## Open nginx and read its logs

13. In the service, open the **Tasks** tab and choose the running task's ID.
14. On the **Configuration** tab, find **Public IP** and choose **open address**, or type `http://` and the address in a new tab. You see the **Welcome to nginx** page. Use `http://`, not `https://`: nothing listens on port 443.
15. Open the task's **Logs** tab. Each browser request is a line like `"GET / HTTP/1.1" 200`. The same lines are in **CloudWatch > Log groups > /ecs/lab-nginx**, in a log stream named `ecs/nginx/` followed by the task ID.

CLI fallback in CloudShell, to find the public IP and call nginx:

```bash
TASK=$(aws ecs list-tasks --cluster lab-cluster --service-name lab-nginx-svc --query "taskArns[0]" --output text)
ENI=$(aws ecs describe-tasks --cluster lab-cluster --tasks "$TASK" --query "tasks[0].attachments[0].details[?name=='networkInterfaceId'].value" --output text)
IP=$(aws ec2 describe-network-interfaces --network-interface-ids "$ENI" --query "NetworkInterfaces[0].Association.PublicIp" --output text)
curl -s "http://$IP" | head -5
aws logs tail /ecs/lab-nginx --since 15m
```

`curl` prints the first lines of the nginx welcome page, and `aws logs tail` prints the access log lines, including the one from CloudShell.

## Scale to two tasks

16. Open the service and choose **Update service**. Set **Desired tasks** to `2` and choose **Update**.
17. Watch the **Tasks** tab: a second task goes from **Provisioning** to **Pending** to **Running**. The **Events** tab records that the service started a task. Each task has its own private and public IP address.
18. Write two or three sentences on what Fargate did for you: there were no EC2 instances to choose, patch, scale or pay for while idle. You described CPU and memory per task, and AWS found the capacity, ran the container and attached a network interface. With the EC2 launch type you would manage the instances in the cluster yourself.

## Check your work

- The nginx welcome page opened from a task's public IP.
- The service showed two running tasks after the update.
- The log group `/ecs/lab-nginx` has log streams with nginx access lines.

## Clean up

The next lab uses AWS Lambda, so remove everything here.

1. Open the service, choose **Update service**, set **Desired tasks** to `0` and choose **Update**. Wait until no tasks run.
2. With the service selected, choose **Delete service**, type `delete` and confirm.
3. Open **Clusters > lab-cluster** and choose **Delete cluster**. Type `delete lab-cluster` and confirm.
4. Open **Task definitions > lab-nginx**, select revision 1 and choose **Actions > Deregister**. You can then choose **Actions > Delete** to remove it completely.
5. In **CloudWatch > Log groups**, select `/ecs/lab-nginx` and choose **Actions > Delete log group(s)**.
6. In the **EC2** console, open **Security groups**, select `lab-nginx-sg` and choose **Actions > Delete security groups**.

You can keep `ecsTaskExecutionRole`: an IAM role costs nothing and other ECS labs reuse it.

CLI version of steps 1 to 3:

```bash
aws ecs update-service --cluster lab-cluster --service lab-nginx-svc --desired-count 0
aws ecs delete-service --cluster lab-cluster --service lab-nginx-svc --force
aws ecs wait services-inactive --cluster lab-cluster --services lab-nginx-svc
aws ecs delete-cluster --cluster lab-cluster
```
