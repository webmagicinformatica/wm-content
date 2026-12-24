# Why infrastructure as code

A new team member needs a test environment that matches production. The person who built production left last year. There is a wiki page, two years old, and a folder of screenshots. Someone spends three days clicking through a cloud console, and the result is still slightly different. Infrastructure as code exists to make this story impossible.

## What infrastructure as code is

**Infrastructure as code (IaC)** means describing your infrastructure (servers, networks, databases, DNS records, permissions) in **files**, and letting a **tool** read those files and make the real infrastructure match them. The files live in version control, next to application code, and every change to the infrastructure starts as a change to a file.

Think of the difference between cooking from memory and cooking from a written recipe. From memory, every meal comes out a little different and only one person can make it. A written recipe can be followed by anyone, gives the same result each time, and can be improved and shared.

## The problems with manual changes

Clicking through a console, or typing commands by hand, works once. It breaks down when you need to do the same thing many times:

- **Slow**: every environment is built by hand, step by step.
- **Hard to repeat**: the steps live in someone's head or an out-of-date document.
- **Easy to get slightly wrong**: one setting differs here, a firewall rule there. Environments drift apart over time; this is **configuration drift**. A server that has been changed by hand so often that nobody could rebuild it is called a **snowflake server**.
- **No record**: nobody can say who changed what, when, or why.

## The benefits

With infrastructure described in files:

- **Repeatable environments**: dev, test and production are built from the same files, so they are the same, apart from the differences you choose (such as size).
- **Speed**: creating an environment takes one command instead of days of clicking.
- **Version control**: every change has a history, an author and a message. You can see what changed and go back.
- **Code review**: a change is proposed in a **pull request**. Teammates see the exact difference in the files, and often the tool's preview of what will happen, **before** anything changes.
- **Fewer mistakes**: the same tested steps run every time, without typos.
- **Documentation that is always current**: the files are the description of what exists, so they cannot go out of date the way a wiki page can.

## Recovery, scaling and clean-up

- **Disaster recovery**: if an environment is lost, rebuild it from the files.
- **Scaling**: need the same setup in one more region? Apply the same files with a different region setting.
- **Cost and clean-up**: a temporary test environment can be removed completely with one command, so nothing is left running and costing money.

## What it does not remove

IaC does not replace understanding. You still need to know what a network, a database or a permission does and how to design them well. A tool automates **good decisions and bad ones** equally: a mistake in a file is repeated in every environment built from it. That is one more reason the review step matters.

## Worked example: a change through a pull request

A team wants a larger web server. Instead of opening the console, an engineer changes one line in a file and opens a pull request:

```diff
 resource "aws_instance" "web" {
   ami           = "ami-0123456789abcdef0"
-  instance_type = "t3.micro"
+  instance_type = "t3.small"
 }
```

The pipeline posts the tool's preview: one server updated, nothing destroyed. A teammate reviews the change and approves it. After the merge, the pipeline applies it. Months later, anyone can find out when the server changed size, who did it and why, from the history of one file.

## Try it

You only need a text editor and a Git repository for this.

1. Pick one piece of infrastructure you have built by hand, such as a server or a storage bucket.
2. Write down every setting you chose, as `name = value` lines, in a plain text file called `server.txt`.
3. Commit it to a Git repository.
4. Change one value, commit again, and look at `git log -p` to see the history and the exact difference.
5. Ask yourself which of those settings you would have remembered a year from now.
6. Clean up: delete the practice repository if you don't want to keep it.

## Common mistakes

- Thinking IaC means "no need to understand the infrastructure". The tool applies your decisions; it does not make them.
- Making "quick fixes" in the console after adopting IaC. The files and reality drift apart, and the next apply may undo the fix.
- Keeping IaC files outside version control, which loses history and review.
- Treating IaC as only a speed tool. Its biggest wins are repeatability, review and a record of every change.

## Key terms

- **Infrastructure as code (IaC)**: describing infrastructure in files that a tool reads and applies.
- **Configuration drift**: environments or servers slowly becoming different from each other or from their description.
- **Snowflake server**: a server changed by hand so often that nobody can rebuild it.
- **Pull request**: a proposed change that others review before it is merged.
- **Repeatable environment**: an environment built the same way, every time, from the same files.
