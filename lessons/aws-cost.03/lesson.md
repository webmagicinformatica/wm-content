# Data transfer and storage pricing: what is free, what is charged, and storage tiers

A video start-up uploads terabytes of footage to AWS and pays nothing for the upload. Then its first viewers arrive, and a new line appears on the bill: data transfer out. A month later it notices it is paying top price to store old footage nobody watches. Both surprises come from two pricing ideas: data transfer rules and storage tiers.

## Data transfer: a toll road

Think of data transfer as a toll road. Getting into town is free, but there is a toll to leave, or to drive to another city.

| Direction | Typical charge |
|---|---|
| **In** to AWS from the internet | Free |
| **Out** from AWS to the internet | Charged per GB, after a monthly free allowance |
| Between **AWS Regions** | Charged |
| Between **Availability Zones** in one Region | Usually charged, in each direction |
| Within **one Availability Zone** using private IP addresses | Usually free |
| From AWS origins (such as Amazon S3 or EC2) to **Amazon CloudFront** | Not charged |

Prices and exceptions differ by service, so always check that service's pricing page.

### Amazon CloudFront

**Amazon CloudFront** is AWS's content delivery network. It caches content at edge locations close to users. Because transfer from AWS origins to CloudFront is not charged, and CloudFront has its own pricing for delivery to users, putting CloudFront in front of your content can lower your delivery cost as well as make it faster.

## What you pay for in storage

Storage bills are made of several parts:

- **GB-month**: how much you store, and for how long.
- **Requests**: for example PUT and GET requests to Amazon S3.
- **Retrieval fees**: some colder classes charge per GB retrieved.
- **Minimum storage duration**: some classes charge for a minimum number of days even if you delete earlier.
- **Data transfer**: the rules above.

## Amazon S3 storage classes: a staircase

As you go down the staircase, the price per GB stored goes down and the cost or time to retrieve goes up.

| Class | Use it for |
|---|---|
| **S3 Standard** | Frequently accessed data |
| **S3 Intelligent-Tiering** | Unknown or changing access patterns; moves objects between tiers automatically |
| **S3 Standard-IA** | Infrequently accessed data that still needs quick access |
| **S3 One Zone-IA** | Infrequent, re-creatable data stored in one AZ only |
| **S3 Glacier Instant Retrieval** | Archive data accessed rarely but needed in milliseconds |
| **S3 Glacier Flexible Retrieval** | Archive data retrieved in minutes to hours |
| **S3 Glacier Deep Archive** | Long-term archives retrieved in hours; the lowest storage price |

**Lifecycle rules** move objects to cheaper classes, or delete them, after a set number of days. They save money when you know your data cools down over time. If you don't know the pattern, S3 Intelligent-Tiering does the moving for you.

## Amazon EBS vs Amazon EFS

- **Amazon EBS** (block storage for an EC2 instance): you pay for the **provisioned** size in GB, whether you fill it or not, plus extra performance (IOPS, throughput) on some volume types, and for **snapshots** stored.
- **Amazon EFS** (shared file system): you pay for the data you **actually store**. Its **Infrequent Access** and **Archive** storage classes lower the price for files you rarely read.

## The source of truth

Each service's **pricing page** and the **AWS Pricing Calculator** give current prices for each Region. Prices differ between Regions, so check the Region you plan to use.

## Worked example: the video start-up

1. Uploads into Amazon S3: free transfer in.
2. Viewers streaming from S3 directly: data transfer out charged per GB. The team puts **CloudFront** in front, so S3-to-CloudFront transfer is not charged and delivery is cached near viewers.
3. Raw footage older than 30 days moves by **lifecycle rule** to S3 Glacier Flexible Retrieval; after a year to S3 Glacier Deep Archive.
4. A processing fleet keeps its EC2 instances and data in one AZ where possible, avoiding cross-AZ transfer for its heaviest traffic.

## Try it

1. Open the **AWS Pricing Calculator** and add Amazon S3. Enter 1,000 GB in S3 Standard and compare the estimate with the same amount in S3 Glacier Deep Archive.
2. Add some data transfer out to the internet and see how it changes the total.
3. Nothing was created in your account. If you saved an estimate, you can simply leave it.

## Exam tips

- Data **in** from the internet is free; data **out** to the internet is charged.
- Transfer between Regions costs money; transfer within one AZ over private IP is usually free.
- **S3 Intelligent-Tiering** suits unknown or changing access patterns; **lifecycle rules** suit predictable ageing.
- **S3 Glacier Deep Archive** is the lowest-cost storage class, with the slowest retrieval.
- Amazon EBS charges for provisioned size; Amazon EFS charges for what you store.

## Key terms

- **Data transfer out**: data leaving AWS to the internet, charged per GB.
- **GB-month**: a unit of storage use: one gigabyte stored for one month.
- **Retrieval fee**: a charge per GB to read data from some colder classes.
- **Lifecycle rule**: an S3 rule that moves or deletes objects after a set time.
- **Edge location**: a CloudFront site close to users that caches content.
