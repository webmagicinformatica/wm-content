# Lab: Mix On-Demand and Spot capacity in one Auto Scaling group

**Goal:** create an Auto Scaling group with a **mixed instances policy**: a base of On-Demand capacity, the rest on **Spot**, spread over two instance types with the `price-capacity-optimized` allocation strategy and **Capacity Rebalancing**. Then check which instances are Spot, compare prices, and see how the group fills capacity.

**Where and cost:** your own AWS account, in AWS CloudShell and the EC2 console, Region us-east-1. About 25 minutes. Four small instances (`t3.micro` and `t3.small`) for about 20 minutes cost a few cents in all, covered by your Free Tier credits; Spot instances cost less than On-Demand. Delete the group at the end.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell** from the top bar. Use one CloudShell tab for the whole lab. The lab uses your account's **default VPC**.

## Part 1: Compare Spot and On-Demand prices

```bash
aws ec2 describe-spot-price-history --instance-types t3.micro t3.small --product-descriptions "Linux/UNIX" \
  --start-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --query 'SpotPriceHistory[].[InstanceType, AvailabilityZone, SpotPrice]' --output table
```

You see the current Spot price per hour for each type in each Availability Zone, for example around US$0.003 to US$0.004 for `t3.micro`. On-Demand `t3.micro` costs about US$0.0104 an hour in us-east-1. Spot is spare EC2 capacity at up to 90% off; AWS can take it back with a **two-minute warning** when it needs the capacity. Spot prices change slowly with long-term supply and demand; there's no bidding.

## Part 2: A launch template

```bash
AMI=$(aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --query Parameter.Value --output text)
aws ec2 create-launch-template --launch-template-name saa-lab-mixed \
  --launch-template-data "{\"ImageId\":\"$AMI\",\"InstanceType\":\"t3.micro\",
    \"TagSpecifications\":[{\"ResourceType\":\"instance\",\"Tags\":[{\"Key\":\"Name\",\"Value\":\"saa-lab-mixed\"}]}]}" \
  --query LaunchTemplate.LaunchTemplateId --output text
ZONES=$(aws ec2 describe-instance-type-offerings --location-type availability-zone \
  --filters Name=instance-type,Values=t3.micro --query 'InstanceTypeOfferings[].Location' --output text | tr '\t' ',')
SUBNETS=$(aws ec2 describe-subnets --filters Name=default-for-az,Values=true Name=availability-zone,Values=$ZONES \
  --query 'Subnets[].SubnetId' --output text | tr '\t' ',')
echo $SUBNETS
```

The instances run nothing; they only show how the group buys capacity. `SUBNETS` lists your default VPC's subnets in every Availability Zone that offers `t3.micro` (one us-east-1 zone doesn't), so that Spot can use whichever zone has capacity.

## Part 3: The group with a mixed instances policy

```bash
cat > mixed.json <<'EOF'
{
  "LaunchTemplate": {
    "LaunchTemplateSpecification": {"LaunchTemplateName": "saa-lab-mixed", "Version": "$Latest"},
    "Overrides": [{"InstanceType": "t3.micro"}, {"InstanceType": "t3.small"}]
  },
  "InstancesDistribution": {
    "OnDemandBaseCapacity": 1,
    "OnDemandPercentageAboveBaseCapacity": 0,
    "SpotAllocationStrategy": "price-capacity-optimized"
  }
}
EOF
aws autoscaling create-auto-scaling-group --auto-scaling-group-name saa-lab-mixed \
  --mixed-instances-policy file://mixed.json --min-size 0 --max-size 4 --desired-capacity 4 \
  --vpc-zone-identifier "$SUBNETS" --capacity-rebalance
sleep 90
aws autoscaling describe-auto-scaling-groups --auto-scaling-group-names saa-lab-mixed \
  --query 'AutoScalingGroups[0].Instances[].[InstanceId, InstanceType, AvailabilityZone, LifecycleState]' --output table
```

What the policy says:

- **`OnDemandBaseCapacity: 1`**: the first instance is always On-Demand, so a minimum of capacity can't be taken back.
- **`OnDemandPercentageAboveBaseCapacity: 0`**: everything above the base is Spot. With 50, half of the extra capacity would be On-Demand.
- **`Overrides`**: two instance types the group may use. More types and more zones mean more Spot pools to choose from, so fewer interruptions.
- **`price-capacity-optimized`**: AWS picks the Spot pools least likely to be interrupted, and among them the cheapest. This is the recommended strategy.
- **`--capacity-rebalance`**: when AWS signals that a Spot instance is at higher risk of interruption, the group launches a replacement **before** the instance is taken back.

After 90 seconds the table lists four instances, `InService` or `Pending`, spread across zones.

## Part 4: Which instances are Spot?

```bash
aws ec2 describe-instances --filters Name=tag:Name,Values=saa-lab-mixed Name=instance-state-name,Values=pending,running \
  --query "Reservations[].Instances[].[InstanceId, InstanceType, InstanceLifecycle || 'on-demand', Placement.AvailabilityZone]" \
  --output table
```

One instance shows `on-demand` and three show `spot`. `InstanceLifecycle` is set only for Spot instances, so the query fills in `on-demand` when it's empty.

In the console, open **EC2**, **Auto Scaling groups**, `saa-lab-mixed`:

- The **Details** tab shows the instance purchase options: 1 On-Demand base, then 0% On-Demand and 100% Spot above it.
- The **Activity** tab shows each launch.
- In **EC2**, **Spot Requests**, you see the three Spot requests the group made for you, with state **active** and status `fulfilled`.

## Part 5: Change the mix

Make half of the capacity above the base On-Demand:

```bash
sed -i 's/"OnDemandPercentageAboveBaseCapacity": 0/"OnDemandPercentageAboveBaseCapacity": 50/' mixed.json
aws autoscaling update-auto-scaling-group --auto-scaling-group-name saa-lab-mixed --mixed-instances-policy file://mixed.json
aws autoscaling start-instance-refresh --auto-scaling-group-name saa-lab-mixed \
  --preferences '{"MinHealthyPercentage": 50, "InstanceWarmup": 30}' --query InstanceRefreshId --output text
```

The update applies to **new** launches. The **instance refresh** replaces the running instances in batches so that the group matches the new policy. After 5 to 10 minutes, run the Part 4 query again: the base plus half of the other three, rounded in favour of On-Demand: typically three `on-demand` and one `spot`, or close to it while the refresh finishes. Follow it with:

```bash
aws autoscaling describe-instance-refreshes --auto-scaling-group-name saa-lab-mixed \
  --query 'InstanceRefreshes[0].[Status, PercentageComplete]' --output text
```

Use Spot for **stateless, fault-tolerant** work behind a load balancer, batch jobs and CI workers, never for a single database or anything that can't lose an instance with two minutes' notice.

## Check your work

- The group runs four instances across your default subnets: one On-Demand and three Spot in Part 4.
- After the refresh, more of the instances are On-Demand (typically three of four).

## Clean up

```bash
aws autoscaling delete-auto-scaling-group --auto-scaling-group-name saa-lab-mixed --force-delete
sleep 60
aws ec2 describe-instances --filters Name=tag:Name,Values=saa-lab-mixed Name=instance-state-name,Values=pending,running,shutting-down \
  --query 'length(Reservations[].Instances[])'
aws ec2 delete-launch-template --launch-template-name saa-lab-mixed --query LaunchTemplate.LaunchTemplateName --output text
rm -f mixed.json
```

`--force-delete` deletes the group and terminates its instances, including an instance refresh still running. Run the count again until it shows `0`.

## Troubleshooting

- **`describe-subnets` returns nothing**: your account has no default VPC. Create one with `aws ec2 create-default-vpc`, and delete it after the lab if you didn't have one.
- **Fewer than four instances, with Spot errors in the Activity tab**: Spot capacity, or your account's Spot vCPU quota, can be short. New accounts, including accounts on the Free plan, sometimes have low Spot limits. Read the message in the **Activity** tab, and check **Service Quotas**, **Amazon EC2**, "All Standard (A, C, D, H, I, M, R, T, Z) Spot Instance Requests". The On-Demand base still launches. If Spot isn't available on your account's plan, only the On-Demand base launches; read Parts 3 to 5 to see how it would work.
- **`InvalidParameterCombination` about `$Latest`**: check the launch template name in `mixed.json` is `saa-lab-mixed`.
- **The instance refresh fails**: read the reason with the `describe-instance-refreshes` command; you can still delete the group.
