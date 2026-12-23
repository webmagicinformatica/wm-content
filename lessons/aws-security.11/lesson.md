# Security help on AWS: Trusted Advisor checks, AWS Marketplace products, security resources and abuse reports

A small team has just moved to AWS. Nobody on it is a security specialist. They want to know three things: is anything in our account obviously unsafe, can we buy the firewall we already use on premises, and where do we read up on AWS security? A fourth question comes later, when their logs show an AWS IP address scanning their servers: who do we tell? AWS has an answer for each.

## AWS Trusted Advisor security checks

**AWS Trusted Advisor** inspects your account and recommends improvements against best practices. Its security checks include, for example:

- **Amazon S3 bucket permissions**: buckets that allow open access.
- **Security groups**: rules that allow unrestricted access (from anywhere) to specific ports.
- **MFA on the root user**: whether the root user has multi-factor authentication turned on.
- **Exposed access keys**: access keys found in popular public code repositories.

Results use colours: **red** means action recommended, **yellow** means investigate, **green** means no problem found. The **core checks**, including several security checks, are available to every account. The full set comes with paid support plans (AWS Business Support+ and higher).

## AWS Marketplace for security products

**AWS Marketplace** is a digital catalogue of third-party software, data and services that run on AWS. For security you can find, for example, next-generation firewalls, endpoint protection, and SIEM (security information and event management) tools. Many offer free trials. You subscribe in a few clicks and the charges appear on your **AWS bill**, so there is no separate purchase process for each vendor.

## Where to read about AWS security

| Resource | What it is for |
|---|---|
| **AWS Security Center** (aws.amazon.com/security) | The starting point for AWS security information, compliance and resources |
| **AWS Security Blog** | Articles and walkthroughs from AWS security experts |
| **AWS Knowledge Center** | Answers to the questions AWS Support is asked most often, including security ones |
| **Security bulletins** | Notices about vulnerabilities and how they affect AWS services |
| **Security pillar whitepaper** | The AWS Well-Architected Framework's guidance on security design |
| **Service documentation** | Each service's guide has its own **Security** chapter |
| **AWS re:Post** | A community question-and-answer site with answers from AWS experts and the community |

## Reporting abuse: the AWS Trust and Safety team

If you see AWS resources being used for abuse, report it to the **AWS Trust and Safety team**. Examples of abuse:

- spam sent from AWS IP addresses,
- port scanning or intrusion attempts,
- denial of service attacks coming from AWS IP addresses,
- websites hosting malware or phishing content.

Use the **abuse report form** linked from the AWS abuse reporting page, and include details such as the IP address, time stamps and logs. This is also the route if you receive an abuse notice about your own resources: AWS contacts you, and you must fix the problem. The Trust and Safety team handles abuse; it is not technical support for your own workloads.

## Worked example

1. The team opens **Trusted Advisor** and sees a red item: a security group allows SSH from anywhere. They restrict it to their office range.
2. Another item shows the root user has no MFA. They turn it on.
3. They need the same firewall brand they use on premises. They find it in **AWS Marketplace**, start a free trial, and the later charges appear on their AWS bill.
4. Their logs show repeated port scans from an AWS IP address. They fill in the **abuse report form** with the logs.
5. For ongoing learning, they follow the **AWS Security Blog** and read the **security pillar** whitepaper.

## Try it

1. In the AWS Management Console open **Trusted Advisor** and choose **Security**. Look at which checks are green, yellow or red.
2. Open **AWS Marketplace** and search for "firewall". Look at the pricing options of one product, without subscribing.
3. Visit aws.amazon.com/security and find the link to the AWS Security Blog. Nothing was created, so there is nothing to clean up.

## Exam tips

- Checks for open security groups, public buckets or root MFA point to **AWS Trusted Advisor**; core security checks are free for every account.
- Buying third-party security software that runs on AWS and is billed on your AWS bill points to **AWS Marketplace**.
- Reporting spam, port scanning or DDoS from AWS resources points to the **AWS Trust and Safety team** (abuse form).
- Answers to common support questions: **AWS Knowledge Center**; community questions: **AWS re:Post**.

## Key terms

- **Trusted Advisor check**: an automated test of your account against a best practice.
- **AWS Marketplace**: AWS's catalogue of third-party software, data and services.
- **SIEM**: a tool that collects and analyses security events from many sources.
- **Abuse**: use of AWS resources for spam, attacks, malware or other harmful activity.
- **AWS Trust and Safety team**: the team that handles reports of abuse of AWS resources.
