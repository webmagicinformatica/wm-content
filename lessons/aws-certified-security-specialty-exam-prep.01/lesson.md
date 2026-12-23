# The SCS-C03 exam: six domains, 65 questions, 170 minutes

Imagine you have twelve weeks before your exam date and a long list of AWS security services to learn. Where do you start? The answer is the official exam guide. It tells you who the exam is for, how it is scored, and how much each topic counts. Once you know that, you can spend your time where the points are.

The facts below come from the AWS Certified Security - Specialty (SCS-C03) exam guide and certification page. AWS changes these details from time to time, so check the official certification page before you book.

## Who the exam is for

The exam is for people who secure workloads on AWS: security engineers, cloud and DevOps engineers, and architects who own security decisions. The exam guide recommends the equivalent of about 3 to 5 years of experience securing cloud solutions. The certification page also mentions IT security experience plus at least two years of hands-on work securing AWS workloads.

It tells you the level: questions assume you know IAM, VPC, EC2 and S3, and ask you to choose between good designs.

## Format and scoring

| Item | SCS-C03 |
|---|---|
| Questions | 65: 50 scored and 15 unscored |
| Time | 170 minutes |
| Question types in the guide | Multiple choice, multiple response, ordering, matching |
| Score | Scaled, 100 to 1,000 |
| Passing score | 750 |
| Scoring model | Compensatory |

Some points that matter on exam day:

- **Unscored questions** are there so AWS can test them for future exams. They are not marked, so you can't tell which 15 they are. Answer every question as if it counts.
- **Multiple choice** has one correct answer out of four. **Multiple response** has two or more correct answers out of five or more, and the question says how many to pick.
- **Ordering** asks you to put three to five steps in the right order. **Matching** asks you to match three to seven prompts to the right responses.
- **Compensatory scoring** means there is no pass mark per domain. You need 750 overall, so a strong result in one domain can make up for a weaker one.
- **No penalty for guessing.** An unanswered question is simply wrong. Never leave a question blank.

## The six domains and their weights

| Domain | Weight |
|---|---|
| 1. Detection | 16% |
| 2. Incident Response | 14% |
| 3. Infrastructure Security | 18% |
| 4. Identity and Access Management | 20% |
| 5. Data Protection | 18% |
| 6. Security Foundations and Governance | 14% |

Identity and Access Management carries the most weight, but even the lightest domains are 14% of the scored questions.

## What changed from SCS-C02

SCS-C03 replaced SCS-C02 on 2 December 2025. If you find older study material, watch for these changes:

- Detection and Incident Response are now **two separate domains**.
- Identity and Access Management rose to **20%**, and Infrastructure Security fell to 18%.
- New topics include guardrails for **generative AI** applications (with the OWASP Top 10 for LLM Applications), ingesting data in **OCSF** format, third-party WAF rules, encryption in transit between resources, **masking sensitive data**, **imported versus AWS-generated key material**, and keys and certificates across Regions.
- Some topics were removed, such as the AWS Security Finding Format (ASFF), host-based firewalls and VPC Reachability Analyzer.

## What is out of scope

The guide lists tasks the candidate is not expected to do. These include designing cryptographic algorithms, analysing traffic at the packet level, architecting whole cloud deployments, managing end-user computers and training machine learning models. If an answer option depends on one of these, it is unlikely to be the point of the question.

## Booking and validity

At the time of writing, the exam costs US$300, and a voucher from an earlier AWS certification gives a discount. You can take it at a Pearson VUE test centre or online with a remote proctor. The certification is valid for 3 years. Prices, languages and policies change, so check the official certification page before you book.

## Worked example: planning by weight

Priya has 60 study hours. She shares them by weight:

- Identity and Access Management: 20% of 60 = 12 hours
- Infrastructure Security and Data Protection: 18% each = about 11 hours each
- Detection: 16% = about 10 hours
- Incident Response and Governance: 14% each = about 8 hours each

That adds up to 60. She is already strong on networking, so she moves two hours from Infrastructure Security to Incident Response, her weakest area. Compensatory scoring means she does not need to be perfect everywhere, but she can't ignore any domain.

## How the course maps to the domains

Each section of the course follows one part of the exam guide, and each lesson is tagged with its domain. Sections on identity, authorization and multi-account governance cover Domains 4 and 6. Logging and detection cover Domain 1, and incident response covers Domain 2. Edge, network and compute security cover Domain 3, and the data protection sections cover Domain 5. Every section ends with a quiz, most have a short lab in your own AWS account, and two full mock exams let you practise under exam timing.

## Try it

1. Open the AWS Certified Security - Specialty certification page and the SCS-C03 exam guide.
2. Confirm the question count, time, passing score and fee shown today.
3. In a spreadsheet, list the six domains and their weights.
4. Enter your own study hours and work out each domain's share.
5. Mark your two weakest domains and move a few hours toward them.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Studying from SCS-C02 material without checking what changed.
- Leaving hard questions blank. A guess can score, a blank cannot.
- Treating 750 as 75% of questions correct. It is a point on a scaled score.
- Skipping a 14% domain because it looks small.

## Key terms

- **Scaled score**: your result converted to a 100 to 1,000 scale so that every exam form is judged fairly.
- **Unscored question**: a question AWS is testing for future use; it doesn't count and isn't marked.
- **Compensatory scoring**: only the overall score must pass, not each domain.
- **Domain**: one of the six topic areas in the exam guide, each with a weight.
