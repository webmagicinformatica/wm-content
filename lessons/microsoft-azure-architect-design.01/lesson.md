# The AZ-305 exam: four design domains, case studies and the Expert certification

A client asks you to move their shop, their file servers and their customer database to Azure. They want it secure, cheap to run and back online within an hour if a region fails. They don't ask you to click through the portal. They ask you what to build and why. That is the job the AZ-305 exam tests.

## Who the exam is for

AZ-305, *Designing Microsoft Azure Infrastructure Solutions*, is for Azure solutions architects. An architect turns business requirements into Azure designs that follow two Microsoft frameworks: the **Azure Well-Architected Framework** and the **Cloud Adoption Framework for Azure**. You work with developers, administrators, security engineers and data engineers, and you advise the people who pay for the solution.

The exam expects advanced experience across IT operations: networking, virtualization, identity, security, business continuity, disaster recovery, data platforms and governance. Above all, it expects you to see how a decision in one area affects the rest of the solution.

## The certification

Passing AZ-305 earns **Microsoft Certified: Azure Solutions Architect Expert**, but only together with a prerequisite certification: **Microsoft Certified: Azure Administrator Associate** (exam AZ-104). You can take AZ-305 first; the Expert certification is granted when you hold both.

Like other Microsoft role-based certifications, the Expert certification expires after one year. You renew it for free by passing an online renewal assessment on Microsoft Learn in the months before it expires.

## The four domains

The study guide lists the skills measured as of 17 April 2026, grouped into four functional groups:

| Domain | Weight |
|---|---|
| Design identity, governance, and monitoring solutions | 25–30% |
| Design data storage solutions | 20–25% |
| Design business continuity solutions | 15–20% |
| Design infrastructure solutions | 30–35% |

Infrastructure is the largest group: compute, application architecture, migrations and networking. Identity, governance and monitoring come second. Together those two make up more than half of the exam, so plan your study time to match.

## Every objective says "recommend"

Read the objectives and you will see the same verb again and again: *recommend a logging solution*, *recommend a database service tier*, *recommend a high availability solution for compute*. AZ-305 is a design exam. It rarely asks how to configure something. It asks which service, tier or pattern fits a set of requirements, and it expects you to know why the other options don't fit.

That changes how you study. For each service, learn:

- what problem it solves and when it is the best choice,
- its main options, tiers and limits,
- the trade-offs: cost, administration effort, resilience, security, performance,
- the clue words in a requirement that point to it.

## How the exam is delivered

- **Passing score:** 700 on a scale of 1 to 1,000.
- **Question types:** multiple choice, multiple answer, drag-and-drop ordering and, importantly, **case studies**: one long scenario followed by several questions about it.
- **Features:** most questions cover generally available features; commonly used preview features may appear.
- **Languages and price:** the exam is offered in several languages, and the price depends on the country where you take it.

Exam details change, so check the official exam page and study guide before you book.

## How the domains map to study areas

- **Identity, governance and monitoring:** governance, authentication and identity, authorization and secrets, logging and monitoring.
- **Data storage:** relational data, semi-structured and unstructured data, data integration and analysis.
- **Business continuity:** backup and disaster recovery, high availability.
- **Infrastructure:** compute, application architecture, migrations, networking.

Each section ends with a quiz, most have a hands-on lab in your own Azure subscription, and the study plan closes with a full case study, a final review and two practice exams.

## Worked example

A requirement says: "The company wants to minimise administrative effort. The database uses SQL Server Agent jobs and cross-database queries. The application must not be changed." The verb is *recommend*, and the clue words decide it: SQL Server Agent and cross-database queries rule out the simplest platform, "must not be changed" rules out a rewrite, and "minimise administrative effort" rules out running SQL Server on your own virtual machines. What remains is Azure SQL Managed Instance. You will learn each of those services later; for now, notice that the answer came from the requirements, not from a feature list.

## Try it

1. Open the AZ-305 study guide on Microsoft Learn.
2. Count how many objectives start with "Recommend".
3. Pick one objective and write down two services that could meet it.
4. For each, write one requirement that would rule it out.

## Exam tips

- Study by domain weight: infrastructure and identity, governance and monitoring carry the most marks.
- Read every requirement as a filter. Words like "must", "minimise cost" and "least administrative effort" remove options.
- Case studies give you time to read: separate business requirements, technical requirements and constraints before you answer.
- The Expert certification needs AZ-104 too; plan both if you don't hold the Administrator Associate yet.

## Key terms

- **Solutions architect:** the role that turns requirements into a design and explains its trade-offs.
- **Functional group (domain):** one of the four areas of skills the exam measures, with a weight.
- **Case study:** a long scenario followed by several questions about it.
- **Prerequisite certification:** a certification you must hold before the Expert certification is granted.
