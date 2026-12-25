# Lab: Explore Regions, Availability Zones and edge locations

**Goal:** see the AWS global infrastructure from your own account: list the Regions you can use and the ones you must opt in to, list the Availability Zones in a Region and their zone IDs, check which services a Region offers, and find where edge locations fit in.

**Where and cost:** your own AWS account, in the AWS Management Console and AWS CloudShell in your browser, Region US East (N. Virginia) `us-east-1`. About 15 minutes. Everything here only reads information and is free. Don't enable an opt-in Region in this lab.

**Before you start:** sign in as your admin identity and check the Region is `us-east-1`.

## 1. See the Regions in the console

1. Choose the Region name at the top right of the console. The list shows every Region, grouped by area, with its code (for example `us-east-1` for US East (N. Virginia)).
2. Choose your account name at the top right, then **Account**, and scroll to **AWS Regions**. Regions marked **Disabled** are opt-in Regions: newer Regions that you have to enable before you can use them. Read, but don't change anything.

Most Regions launched before March 2019 are enabled by default; newer ones are opt-in.

## 2. List Regions from CloudShell

1. Open **AWS CloudShell** (the terminal icon at the top of the console, or search for CloudShell). Wait for the prompt.
2. List the Regions enabled for your account:

```bash
aws ec2 describe-regions --query 'Regions[].RegionName' --output text | tr '\t' '\n' | sort
```

3. List all Regions, including opt-in ones, with their status:

```bash
aws ec2 describe-regions --all-regions \
  --query 'Regions[].[RegionName,OptInStatus]' --output table
```

`opt-in-not-required` means the Region is on by default; `not-opted-in` means it is an opt-in Region that isn't enabled; `opted-in` means you (or someone) enabled it.

## 3. List Availability Zones and zone IDs

```bash
aws ec2 describe-availability-zones --region us-east-1 \
  --query 'AvailabilityZones[].[ZoneName,ZoneId,ZoneType,State]' --output table
```

You see zones such as `us-east-1a` with zone IDs such as `use1-az1`. Each Availability Zone is one or more separate data centers with its own power and networking, connected to the other zones in the Region by low-latency links.

Zone **names** (`us-east-1a`) are mapped to physical zones differently in each AWS account, so your `us-east-1a` may not be someone else's. Zone **IDs** (`use1-az1`) are the same physical zone in every account. Use IDs when two accounts must line up.

To see Local Zones and Wavelength Zones too (small extensions of a Region close to users), add `--all-availability-zones`:

```bash
aws ec2 describe-availability-zones --region us-east-1 --all-availability-zones \
  --query 'AvailabilityZones[?ZoneType!=`availability-zone`].[ZoneName,ZoneType,OptInStatus]' --output table
```

## 4. Check which services a Region offers

AWS publishes the global infrastructure as public parameters in Systems Manager Parameter Store. Count the services in two Regions:

```bash
for r in us-east-1 ap-south-1; do
  n=$(aws ssm get-parameters-by-path \
        --path /aws/service/global-infrastructure/regions/$r/services \
        --query 'length(Parameters)' --output text --region us-east-1 | tr '\t' '\n' | awk '{s+=$1} END {print s}')
  echo "$r: $n services"
done
```

With text output the CLI applies the query to each page of results, so it prints one count per page; `awk` adds them up. The numbers differ: not every service is in every Region, and new services usually start in a few Regions.

Check one service, for example Amazon Bedrock, in a Region:

```bash
aws ssm get-parameters-by-path \
  --path /aws/service/global-infrastructure/services/bedrock/regions \
  --query 'Parameters[].Value' --output text --region us-east-1 | tr '\t' '\n' | sort | head -20
```

Each line is a Region code where the service is available.

## 5. Find the edge locations

1. Open the **Amazon CloudFront** console and read the start page: CloudFront serves content from edge locations, which are many more sites than Regions, placed in cities close to users.
2. In a new tab, open the AWS global infrastructure page (search the web for "AWS global infrastructure") and compare the number of Regions, Availability Zones and points of presence.

## Check your work

- You can name three Regions enabled for your account and say whether any opt-in Regions are disabled.
- You have a table of `us-east-1` Availability Zones with both names and zone IDs.
- You can say how many services `us-east-1` offers compared with another Region.

## Clean up

Nothing to delete: you only read information. Close CloudShell.

## Troubleshooting

- **The count looks too small**: check the Region code is spelled correctly; an unknown code returns no parameters, and the sum prints nothing.
- **An opt-in Region doesn't appear without `--all-regions`**: that's expected; only enabled Regions are listed by default.
- **`AccessDenied` on `ssm get-parameters-by-path`**: you're not signed in as the admin identity; switch and try again.
