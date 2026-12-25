# Lab: Create a managed NoSQL table in Amazon DynamoDB, then write and query items

## Goal

Use a fully managed database: create a DynamoDB table with one command, write items that don't all have the same attributes, read them by key, query by partition, and delete the table. You'll see what "managed" means (no server, no installation, no patching) and how a key-value design differs from a relational table.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in AWS CloudShell and the DynamoDB console in your browser.
- **Time:** about 20 minutes.
- **Cost:** nothing. The table uses 1 read and 1 write capacity unit, within DynamoDB's always-free allowance of 25 of each, and stores a few bytes.

## Before you start

Sign in to the AWS Management Console and choose a region near you in the Region menu. Open **CloudShell** (the terminal icon in the top bar) and wait for the prompt. Watch the lesson "Relational and NoSQL databases" first.

## 1. Create a table

1. Create a table for course enrolments. Its **primary key** has two parts: the **partition key** `student` and the **sort key** `course`:

```bash
aws dynamodb create-table \
  --table-name Enrolments \
  --attribute-definitions AttributeName=student,AttributeType=S AttributeName=course,AttributeType=S \
  --key-schema AttributeName=student,KeyType=HASH AttributeName=course,KeyType=RANGE \
  --provisioned-throughput ReadCapacityUnits=1,WriteCapacityUnits=1
aws dynamodb wait table-exists --table-name Enrolments
aws dynamodb describe-table --table-name Enrolments --query 'Table.{Status:TableStatus,Key:KeySchema}'
```

`Status` is `ACTIVE`. You declared only the key attributes: everything else is free-form. There is no server, disk or version to choose.

## 2. Write items

2. Add four enrolments. Notice that the items don't all have the same attributes:

```bash
aws dynamodb put-item --table-name Enrolments --item '{"student":{"S":"asha"},"course":{"S":"cloud-fundamentals"},"progress":{"N":"40"}}'
aws dynamodb put-item --table-name Enrolments --item '{"student":{"S":"asha"},"course":{"S":"linux-basics"},"progress":{"N":"100"},"certificate":{"S":"LB-2291"}}'
aws dynamodb put-item --table-name Enrolments --item '{"student":{"S":"ben"},"course":{"S":"cloud-fundamentals"},"progress":{"N":"75"}}'
aws dynamodb put-item --table-name Enrolments --item '{"student":{"S":"chen"},"course":{"S":"networking"},"progress":{"N":"10"},"mentor":{"S":"ravi"}}'
```

Each command returns nothing when it works. `S` marks a string and `N` a number.

## 3. Read and query

3. Read one item by its full key:

```bash
aws dynamodb get-item --table-name Enrolments --key '{"student":{"S":"asha"},"course":{"S":"linux-basics"}}'
```

It returns the item with its `certificate` attribute. A key lookup is fast at any table size.

4. Query every course of one student (one partition):

```bash
aws dynamodb query --table-name Enrolments \
  --key-condition-expression "student = :s" \
  --expression-attribute-values '{":s":{"S":"asha"}}' \
  --query 'Items[].[course.S, progress.N]' --output table
```

Two rows: `cloud-fundamentals` and `linux-basics`, sorted by the sort key.

5. Now find everyone in `cloud-fundamentals`. That isn't a key, so you need a **scan**, which reads the whole table:

```bash
aws dynamodb scan --table-name Enrolments \
  --filter-expression "course = :c" \
  --expression-attribute-values '{":c":{"S":"cloud-fundamentals"}}' \
  --query '{Found:Items[].student.S, Scanned:ScannedCount}'
```

It finds `asha` and `ben`, and `Scanned` is `4`: every item was read to find two. On a big table that is slow and costly. In DynamoDB you design keys (and secondary indexes) around the questions you'll ask; in a relational database you'd write any `WHERE` clause and let indexes help.

6. Update one attribute in place:

```bash
aws dynamodb update-item --table-name Enrolments \
  --key '{"student":{"S":"ben"},"course":{"S":"cloud-fundamentals"}}' \
  --update-expression "SET progress = :p" \
  --expression-attribute-values '{":p":{"N":"90"}}' \
  --return-values UPDATED_NEW
```

It returns the new `progress`, `90`.

## 4. Look in the console

7. Search `DynamoDB` and open it. Select **Tables** > `Enrolments`, then **Explore table items**. You see the four items, with empty cells where an item has no such attribute. Open the **Monitor** tab and the **Backups** tab: metrics and backups are built in, part of what a managed service runs for you.

## Check your work

- `Enrolments` is `ACTIVE` with a partition key `student` and a sort key `course`.
- The query for `asha` returned two courses, and the scan read all four items.
- Ben's progress is `90`.

## Clean up

Delete the table:

```bash
aws dynamodb delete-table --table-name Enrolments --query 'TableDescription.TableStatus'
```

It prints `"DELETING"`. After a few seconds, `aws dynamodb list-tables` no longer lists it.

## Troubleshooting

- **`ResourceInUseException: Table already exists`.** You created it before. Use it, or delete it first and wait a few seconds.
- **`ResourceNotFoundException`.** CloudShell is in a different region from the table. Check the region in the top bar; CloudShell uses the console's region.
- **`Error parsing parameter '--item'`.** A quote or brace is missing. Copy the whole command again; keep the single quotes around the JSON.
