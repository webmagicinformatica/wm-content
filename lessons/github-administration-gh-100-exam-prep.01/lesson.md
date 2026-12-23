# The GH-100 exam: five domains, 100 minutes and what an administrator is tested on

Your manager asks you to "own GitHub" for the company. Overnight you are the person who decides who can sign in, which policies apply, how GitHub Actions runs and what the bill looks like. The GitHub Administration certification (exam GH-100) tests exactly that job. This page explains who the exam is for, how it is delivered and scored, how its five domains are weighted, and how the sections ahead map to them.

## Who the exam is for

The official study guide describes the candidate as someone with experience administering GitHub Enterprise environments: user identity and access management, GitHub Actions, enterprise-level governance, and the features that support secure software development, such as GitHub Advanced Security.

Two details in that description matter for how you study:

- **Both deployments.** Administrators "support both GitHub Enterprise Cloud and Server deployments". Many questions turn on that difference, so always ask yourself whether a feature belongs to GitHub Enterprise Cloud (GHEC), GitHub Enterprise Server (GHES) or both.
- **Working with others.** You collaborate with development, security and operations teams. Expect scenario questions where you must recommend a setting or a standard to one of those teams.

The certification page lists the roles Administrator, DevOps Engineer and Technology Manager, at intermediate level.

## The five domains and their weights

The study guide groups the skills into five domains. These are the skills measured as of July 2026; the guide notes that the exam changed significantly at that point, so check the date on the current guide before you start.

| Domain | Weight |
|---|---|
| Manage GitHub identities and access | 15 to 20% |
| Administer GitHub Enterprise environment | 10 to 15% |
| Implement secure software development and compliance | 25 to 30% |
| Manage GitHub Actions | 20 to 25% |
| Monitor and optimize GitHub usage | 10 to 15% |

Two domains carry about half the exam between them: **secure software development and compliance** (the largest, 25 to 30%) and **GitHub Actions** (20 to 25%). The three smaller domains still carry questions, so none of them can be skipped.

## Format and scoring

| Item | What the exam page says |
|---|---|
| Length | 100 minutes |
| Delivery | Proctored through Pearson VUE, online or at a test centre |
| Passing score | 700 or greater on a scaled score |
| Question count | Not published |
| Item types | May include interactive components |
| Language | English (check the page for changes) |
| Price | Depends on the country or region where you take it |

A scaled score is not a percentage. Your raw points are converted to a common scale so that different sets of questions are judged fairly, and 700 is the passing point on that scale.

Most questions cover features that are generally available. The exam may also include **preview** features that are commonly used, so do not ignore a feature just because it is labelled preview in the documentation.

## Practice, renewal and the details that change

- **Free practice assessment.** Microsoft Learn offers a free practice assessment for the exam. Use it to find weak domains, not to memorise answers.
- **Exam sandbox.** A demo of the exam interface lets you try the question types before the real day.
- **Renewal.** GitHub certifications are renewed on Microsoft Learn during the six months before they expire. Your Learn profile shows the expiry date.
- **Price, languages and retakes.** These differ by country and change over time. Check the exam's scheduling page and the retake policy before you book.

## How the sections map to the domains

The path ahead follows the study guide. Each section ends with a 10-question quiz, most have a guided lab, and two full mock exams at the end mix all five domains.

| Sections | Domain |
|---|---|
| Deployment options, enterprise structure and licensing | Administer the enterprise environment |
| Identities and authentication; roles, teams and auditing access | Identities and access |
| Policies and rulesets; audit logging; repository security features; advisories and response plans; API access | Secure software development and compliance |
| Sharing workflows and policies; runners; encrypted secrets | GitHub Actions |
| Supporting users and developer standards | Administer the enterprise environment |
| Monitor usage and optimize cost | Monitor and optimize usage |
| Final review and exam strategy, then the mock exams | All five |

The labs build one practice organization in your own free account. Each one adds a piece: teams and roles, policies, a ruleset, a security configuration, token and app approval, Actions policies, a runner, secrets and cost controls.

## Worked example: planning your study time

Say you have 40 hours. Take the middle of each weight range and share the hours in proportion:

- Secure software development and compliance, 27.5%: about 11 hours
- GitHub Actions, 22.5%: about 9 hours
- Identities and access, 17.5%: about 7 hours
- Enterprise environment, 12.5%: about 5 hours
- Monitor and optimize, 12.5%: about 5 hours

That is 37 hours, which leaves 3 for the practice assessment and the mock exams. If you already run GitHub Actions every day, move two of its hours to the largest domain.

## Try it

1. Open the GH-100 study guide on Microsoft Learn and note the date of the skills list.
2. Copy the five domains and weights into a spreadsheet.
3. Enter your own total study hours and work out each domain's share.
4. Open the certification page and note the current price for your country and the retake policy.
5. Nothing is created in these steps, so there is nothing to clean up.

## Common mistakes

- Studying only GitHub Enterprise Cloud. The exam expects you to know GitHub Enterprise Server too.
- Reading 700 as 70% of questions. It is a point on a scaled score.
- Skipping the smaller domains because their weights are low.
- Trusting an old price or retake rule from a forum post instead of the exam page.
- Ignoring preview features that many administrators already use.

## Key terms

- **GH-100**: the exam code for the GitHub Administration certification.
- **Domain**: one of the five broad skill areas in the study guide.
- **Weight**: the share of the exam a domain carries, given as a range.
- **Scaled score**: raw points converted to a common scale; 700 is the pass mark.
- **Pearson VUE**: the testing company that delivers and proctors the exam.
- **Practice assessment**: a free set of sample questions on Microsoft Learn.
