# Lambda in a VPC: reaching private resources safely

Your AWS Lambda function needs to read from an Amazon RDS database in private subnets. You attach the function to the VPC, the database query works, and then every call to Amazon S3 or a partner's API starts timing out. Nothing is wrong with your code. Attaching a function to a VPC changes where its traffic goes, and you have to give it a way back out.

## The default: no access to your private network

By default, a Lambda function runs in a **VPC that Lambda manages**. It can reach the internet and public AWS service endpoints, but it **cannot reach resources in your own private subnets**, such as a database, a cache or an internal service.

## Attaching a function to your VPC

To reach private resources, you configure the function with:

- **Subnets**: choose **at least two, in different Availability Zones**, so the function keeps working if one zone has a problem. Usually these are **private** subnets.
- **Security groups**: these control the function's outbound traffic, and other resources can refer to them in their own rules.

Lambda then creates **Hyperplane elastic network interfaces** (ENIs) in those subnets. One ENI is shared by functions that use the same subnet and security group combination, and it is created when you configure the function, not on every invocation, so VPC attachment no longer adds a large cold start.

The **execution role** must be allowed to manage those interfaces: `ec2:CreateNetworkInterface`, `ec2:DescribeNetworkInterfaces` and `ec2:DeleteNetworkInterface`. The AWS managed policy **AWSLambdaVPCAccessExecutionRole** grants them, together with CloudWatch Logs permissions.

## Security groups: function to database

Give the function its own security group, for example `sg-orders-fn`. On the database's security group, add an **inbound** rule that allows the database port (5432 for PostgreSQL, 3306 for MySQL) **from the function's security group**, not from an IP range. Any function or task with that security group can now connect, and nothing else can.

## Getting back out: AWS services and the internet

Once attached to your VPC, the function's traffic goes through your subnets. **The function never gets a public IP address**, even in a public subnet. So:

| To reach | You need |
|---|---|
| The internet (a partner API) | a **NAT gateway** in a public subnet, and a route from the private subnets to it |
| Amazon S3 or Amazon DynamoDB | a **gateway endpoint** (no hourly charge) |
| Other AWS services (Secrets Manager, Amazon SQS, AWS KMS) | an **interface endpoint** powered by **AWS PrivateLink** |

NAT gateways and interface endpoints are billed per hour and per GB; check the current pricing page. Endpoints also keep the traffic on the AWS network, which security teams often prefer.

## Database connections: Amazon RDS Proxy

Lambda scales by adding execution environments, and each one can open its own database connection. A burst of traffic can exhaust the database's connection limit. **Amazon RDS Proxy** sits between the functions and the database, keeps a **pool of connections** and shares them, so a thousand short-lived functions don't mean a thousand connections. It can also use IAM authentication and Secrets Manager, so the function holds no database password.

## Troubleshooting

- **Timeouts calling AWS APIs** from a VPC function usually mean there is **no NAT gateway and no VPC endpoint** for that service. The SDK waits for a connection that never comes.
- **Timeouts connecting to the database** usually mean a **security group rule** is missing, or the subnets have no route to it.
- **Errors creating the function or updating it** about network interfaces usually mean the execution role lacks the EC2 permissions above, or the subnets have run out of free IP addresses.

## Worked example

```python
import boto3
lam = boto3.client("lambda")

lam.update_function_configuration(
    FunctionName="orders-api",
    VpcConfig={
        "SubnetIds": ["subnet-0a1b2c3d4e5f60001", "subnet-0a1b2c3d4e5f60002"],
        "SecurityGroupIds": ["sg-0a1b2c3d4e5f60003"],
    },
)
lam.get_waiter("function_updated_v2").wait(FunctionName="orders-api")
```

The two subnet IDs are private subnets in different Availability Zones; the security group is the function's own. After this change, add a gateway endpoint for Amazon S3 if the function reads from it.

## Try it

1. In the default VPC, create a security group `dev-fn-sg` with no inbound rules.
2. Create a Python function `dev-vpc` whose handler calls `boto3.client("s3").list_buckets()`, with a 10-second timeout, and attach the **AWSLambdaVPCAccessExecutionRole** policy to its role.
3. Under **Configuration > VPC**, choose the default VPC, two subnets and `dev-fn-sg`. Test it and watch it time out (default subnets are public, but the function gets no public IP).
4. In the VPC console, create a **gateway endpoint** for Amazon S3 on the default VPC's route table, and test again: it succeeds.
5. Clean up: delete the function, its log group, the endpoint and the security group. If the security group won't delete because it is in use, wait 20 minutes for Lambda to remove its network interface and try again.

## Exam tips

- To reach private resources, attach the function to subnets in two or more Availability Zones, with security groups.
- The execution role needs ENI permissions; AWSLambdaVPCAccessExecutionRole provides them.
- A VPC function reaches the internet only through a NAT gateway, and AWS services through a NAT gateway or VPC endpoints.
- Allow the function's security group in the database's inbound rule; use RDS Proxy for many concurrent connections.

## Key terms

- **Hyperplane ENI**: a shared network interface Lambda creates in your subnets.
- **NAT gateway**: lets private subnets start connections to the internet.
- **Gateway endpoint**: a route-table entry to Amazon S3 or DynamoDB.
- **Interface endpoint**: a private IP address in your subnet for an AWS service, using AWS PrivateLink.
