# Getting access and your first week on site

It is your first Monday at Saffron Freight's office in Pune. You have a laptop, a visitor badge and a six-week pilot to deliver: an assistant that drafts replies to "where is my shipment?" tickets for agents to approve. You do not yet have a single login. What you do in the next five days decides whether week two is spent building or waiting.

## Why access comes first

On most engagements, getting access takes longer than building. Each item has its own owner, its own form and its own queue:

- accounts for each system, usually through the customer's single sign-on (SSO);
- a VPN or another approved route into their network;
- a test environment to build in;
- data access that someone has approved in writing;
- sometimes a customer laptop, a badge or a background check.

So you request all of them on day one, not on the day you need them. Each request gets a named owner and a due date, and those dates go into the scope document's assumptions ("Saffron provides read access to TrackOne by day 3"). Then a late item shows up as a risk you can discuss, not as a silent slip in week four.

## A week-one checklist

Keep one table and review it every day of the first week.

| What | Owner at customer | Due |
|---|---|---|
| SSO accounts for the FDE and one Aster AI colleague | Anil Desai (IT platform) | Day 1 |
| VPN access, or a confirmation that none is needed | Anil Desai | Day 2 |
| HelpDesk Cloud sandbox with API access | Anil Desai | Day 2 |
| TrackOne read-only API client (test environment) | Anil Desai | Day 3 |
| Redacted export of 200 sample WISMO tickets | Meera Iyer (VP Customer Support) | Day 4 |
| Security review kick-off and questionnaire | Fatima Sheikh (information security) | Day 5 |
| Two agents to try early drafts | Priya Menon, Kunal Shah (team leads) | Day 5 |

If an owner says "I'm not the right person", ask who is and update the table on the spot.

## Environments: never test in production

The rule is short: you never test in the customer's production systems. Production is where real customers and real agents are working, and a test ticket, a stray webhook or a bulk query can hurt them.

- **Ask for a sandbox**: a separate copy of the system that real customers never see. SaaS products such as Saffron's ticket system often offer one.
- **Ask for a copy of the data with personal data removed**, or a redacted sample. You can build against realistic tickets without holding names, phone numbers or addresses.
- **Know the system of record** for each fact. At Saffron, TrackOne is the truth about a shipment's status; the ticket system only holds what an agent typed. Your assistant should read status from the system of record.

## Deployment models you will meet

Where the software runs changes what you can install and how data moves. Ask which model applies before you promise a timeline.

| Model | Where it runs | What it changes |
|---|---|---|
| Your company's cloud (SaaS) | The vendor's cloud, as a service | Data travels to the vendor; the security review looks hard at that flow |
| Customer's cloud account or VPC | Inside the customer's own cloud account or virtual private cloud | Data stays in their account; they control network rules and you may need their approval for every resource |
| On-premises | Servers in the customer's data centre | Installing anything follows their processes; hardware and network changes take time |
| Air-gapped | A network with no internet connection | Every package, model and update is carried in and approved; no calls to outside services at all |

## Working agreements

Agree these in the first week and write them down in your shared notes:

- **Channels**: where day-to-day questions go, and where an incident goes.
- **Meeting cadence**: usually one weekly meeting and a written update the same day.
- **Change windows**: when changes may be deployed, and when they may not (for example, month-end or a festival peak).
- **Approvals**: who approves a deployment to the pilot environment.
- **On-call**: if the pilot breaks out of hours, who notices and who they call.

## Follow their change process

Their process may need a ticket, an approval and a window two days away. A shortcut saves two days, but if it breaks something nobody expected, it costs the relationship, and trust is what gets your next request approved quickly. Follow the process, and keep a record of every request you made and when.

## Worked example

On day three, Saffron's TrackOne client is still not ready. You do not wait silently. You email Anil with the original request date, ask for a new date, and log it in the RAID log as a dependency at risk. Meanwhile you build against the redacted export and a stubbed TrackOne response, so the delay costs a day, not a week.

## Try it

1. Pick a project you know (at work or a past one) and imagine joining it as an outside engineer.
2. Write a week-one checklist with the three columns: what, owner at customer, due.
3. Add the deployment model and one sentence on what it changes for you.
4. List the five working agreements and who you would ask about each.
5. Nothing was created outside your notes, so there is nothing to clean up.

## Common mistakes

- **Shared logins.** Using someone else's account breaks the audit trail and the customer's security rules. Wait for your own, and escalate.
- **Copying customer data to a laptop** "just to work offline". Keep data in the places the customer approved.
- **Installing tools without asking.** Even a browser extension or a database client can break their policy.
- Asking for access only when you need it, and treating the change process as optional.

## Key terms

- **Sandbox**: a separate copy of a system for testing, with no real customers on it.
- **System of record**: the system whose data is the official truth for a fact.
- **VPC (virtual private cloud)**: a private network inside a cloud account.
- **Air-gapped**: a network with no connection to the internet.
- **Change window**: an agreed time when changes may be deployed.
