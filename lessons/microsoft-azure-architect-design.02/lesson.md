# Case-study questions: reading requirements and constraints like an architect

You open a case study and see four screens of text about a company called Fabrikam: two datacentres, a web shop, a finance team in Germany, a security team that hates passwords. Then come six questions. The facts you need are all there, but so are many you don't. Reading a case study well is a skill of its own, and it is the same skill an architect uses on a real client brief.

## What a case study looks like

A case study is one long scenario followed by several questions about it. The scenario is split into tabs or headings, usually:

- **Overview:** who the company is, where it operates, what it is planning.
- **Existing environment:** what runs today: servers, identity, networks, applications, data.
- **Requirements:** business requirements (what the company wants to achieve) and technical requirements (what the solution must do).
- **Problem statements or constraints:** limits such as budget, compliance rules or "must not change the application".

You can move between the tabs while you answer that case study's questions. Once you leave the case study and move on, you usually can't go back to it, so finish it before you leave.

## Requirements are filters

The most useful habit is to treat every requirement as a filter. Some words remove options outright:

| Requirement wording | What it removes |
|---|---|
| "minimise administrative effort" | anything you would have to patch, scale or run yourself, such as your own virtual machines |
| "minimise cost" | premium tiers, extra regions or replicas that the requirements don't demand |
| "must not change the application code" | refactoring, new SDKs, a move to a different database engine |
| "meet an RPO of 5 minutes" | daily backups as the only recovery method |
| "data must stay in the EU" | services or replicas in regions outside the EU |
| "must support SQL Server Agent jobs" | platforms that don't support SQL Server Agent |

A hard requirement ("must", "required", "at all times") beats a preference ("should", "prefers"). Apply the hard ones first.

## The architect's method

1. **Sort the facts.** Mark each sentence as a business requirement, a technical requirement, a constraint or background.
2. **List the candidates.** For the question in front of you, name every service that could do the job.
3. **Strike out.** Remove each candidate that breaks a hard requirement.
4. **Choose.** From what is left, pick the one that best meets the preferences, usually the cheapest or the simplest.
5. **Name the trade-off.** Know what you gave up, for example cost for resilience.

## Trade-offs you will meet

- **Cost against resilience:** a second region doubles some costs and protects against a regional outage.
- **Security against simplicity:** private endpoints and firewalls reduce exposure and add design and operations work.
- **Managed PaaS against control:** platform services remove patching but limit what you can change.

The exam rarely rewards the most powerful option. It rewards the option that meets every requirement with the least cost or effort.

## Worked example

A retailer needs:

- single sign-on for staff with their existing Active Directory accounts,
- a public web tier with 99.99% availability,
- all customer data stored in the EU,
- the least administration possible.

Sort and filter. Single sign-on with existing accounts points to Microsoft Entra ID with hybrid identity sync. A 99.99% web tier rules out a single instance in one zone: you need instances across availability zones or regions. EU residency removes regions outside the EU. "Least administration" favours a platform service such as Azure App Service, zone-redundant, over virtual machines. The design is chosen by elimination, and each choice has a reason you can say in one sentence.

## Try it

1. Take any architecture scenario you know, or write five requirements for an imaginary company.
2. Label each sentence: business requirement, technical requirement, constraint or background.
3. For one requirement, list three services that might meet it.
4. Strike out any that break a hard requirement and write one sentence on why the survivor wins.

## Exam tips

- Read the requirements tab first, then the question, then go back for the facts the question needs.
- Hard words ("must", "at all times", "without changing code") remove options before you compare the rest.
- When two answers both work, the requirement words "least cost" or "least administrative effort" break the tie.
- Finish a case study before you leave it: you can't usually return.

## Key terms

- **Business requirement:** what the organisation wants to achieve, such as lower cost or faster releases.
- **Technical requirement:** what the solution must do, such as an RPO or a supported feature.
- **Constraint:** a limit the design must respect, such as a budget, a regulation or no code changes.
- **Trade-off:** what a design gives up to gain something else.
