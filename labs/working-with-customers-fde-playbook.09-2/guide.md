# Lab: Write the handover pack and a product feedback note

**Goal:** write the handover pack that lets Saffron's IT platform team run the WISMO drafting assistant without you, with an exit checklist, and write one evidence-backed product feedback note for Aster AI's product team.

**Where and cost:** your private `fde-playbook` folder of Markdown documents on your computer (or a private GitHub repository). About 30 minutes. Nothing to install and nothing to pay.

**Before you start:** continue in your `fde-playbook` folder from the readout lab; keep `05-integration-design.md`, `04-data-handling.md` and `09-exec-readout.md` open. Rajesh Nair approved "go" for phase one: all WISMO agents in Pune. Saffron Freight, Aster AI, HelpDesk Cloud, TrackOne and every person here are fictional.

## The case material

**The system you are handing over.**

- HelpDesk Cloud sends a signed webhook for each new ticket; polling every 15 minutes is the fallback.
- The assistant service (run by Aster AI in the cloud region Saffron chose) classifies the ticket, calls `get_ticket` and `get_shipment_status`, and writes a draft with `draft_reply`. Agents approve every draft.
- TrackOne is read with an OAuth 2.0 client (scope `shipments.read`). Status codes are normalised (case and separators) and a status-mapping table turns them into reply wording.
- Logs keep ticket ids, tool calls and outcomes, with customer details masked, for 30 days.
- The golden set has 150 redacted WISMO tickets with expected status and reply points; it was re-run after every change, including the fix for incident CHG-4471.
- Who releases what after handover (agreed with Anil Desai and Vikram Rao): Aster AI runs the assistant service and releases new versions of it through Aster AI's release process, re-running the golden set first, as it did for the week-5 fix. Saffron IT owns the connector configuration (webhook, API clients, alert thresholds) and the status-mapping table, and changes them through its Thursday change board, or as an emergency change when drafts are affected.

**Who is who after you leave.**

- Anil Desai, IT platform manager: agreed in week 1 that his team owns the integration in production: the connector configuration and the status-mapping table. Two of his engineers, Rohit and Deepa, joined the week-5 incident call.
- Meera Iyer, VP Customer Support: owns how the assistant is used in support.
- Priya Menon and Kunal Shah, team leads: weekly quality spot checks.
- Aster AI support desk: business hours, Monday to Saturday, with an urgent route for production outages. Vikram Rao (account executive) for contract questions. Lena Fischer is Aster AI's product manager for the assistant.

**Credentials in use at the end of the pilot.**

| Credential | Created by | Stored in |
|---|---|---|
| HelpDesk Cloud webhook signing secret | you | Saffron's secrets manager |
| HelpDesk Cloud API client (`tickets.read`, `tickets.drafts.write`) | you, under your Aster AI account | Saffron's secrets manager |
| TrackOne OAuth client, production | Anil's team | Saffron's secrets manager |
| TrackOne OAuth client, test | you | your laptop's `.env` file during week 2, then moved to the secrets manager |

**Your field notes.**

1. Week 2: TrackOne's status codes did not match what agents say to customers (`OUT_FOR_DELIVERY` means "out for delivery", `RTO_INITIATED` means "being returned"). You hand-built a mapping table of 23 codes with Priya. It took about two days, including testing.
2. Week 5, Monday: change CHG-4471 (TrackOne 5.0) turned multi-word codes such as `IN_TRANSIT` into `in-transit`. From 07:58 to 11:40, 112 of 214 drafts (52%) said "status unknown" (a SEV2 incident). You added a normalisation step (case and separators) before the mapping, and a custom alert on unknown values.
3. In the Aster AI FDE channel, two other FDEs said they built similar status mappings for two other logistics customers this year. One also had an outage when the customer's codes changed.
4. Hindi drafts: agents such as Sneha edit Hindi and Hinglish drafts more heavily than English ones. You have only a handful of Hindi examples in the golden set, so you cannot yet say how often this happens.
5. A team lead asked for the drafts to use Saffron's exact sign-off line. You changed the template in ten minutes.

## Step 1: Write the handover pack

1. Create `09-handover.md` with the heading `# Saffron Freight WISMO assistant: handover pack`.
2. Add `## Owner`: the named owner, the team, the business owner and the date ownership starts.
3. Add `## Architecture`: five to eight lines or a small text diagram of the data flow, from webhook to draft, with what data moves where.
4. Add `## Deploy and roll back`: numbered steps to release a new version, re-run the golden set before release, and return to the previous version. Say who releases what: Aster AI releases the assistant service through its own release process; Saffron IT changes the connector configuration and the status-mapping table through its change board, which meets on Thursdays.
5. Add `## Runbook` with three entries. Use this template for each:

```text
Failure:
Signal (alert or symptom):
Likely cause:
First steps:
  1.
  2.
  3.
If not fixed in 30 minutes:
Owner, and who to escalate to:
```

   Suggested failures: drafts say "status unknown"; webhooks stop arriving; TrackOne returns errors or HTTP 429.
6. Add `## Monitoring and alerts`: what is watched, the threshold, and who receives each alert.
7. Add `## Credentials`: a table with **Credential**, **Owner after handover**, **Where stored**, **Rotation**. Every credential must end up owned by Saffron's team, not in your name.
8. Add `## Evaluation set`: where the golden set lives, how to re-run it, and the pass mark before any release.
9. Add `## Known issues`: at least two, with their workarounds.

## Step 2: Add the exit checklist

1. Add `## Exit checklist` to `09-handover.md` with three groups: **People**, **Access**, **Data**.
2. Under **People**: training sessions for Anil's engineers and for team leads, and a session where Rohit or Deepa changes the status-mapping table through the change process and rolls it back while you only watch.
3. Under **Access**: each of your accounts and clients to revoke, and each credential to move and rotate.
4. Under **Data**: the test exports, local copies and pilot logs to delete as the data-handling note agreed, and who confirms it.
5. Add `## Support after the pilot`: who Saffron contacts at Aster AI, when, and how to raise an urgent issue.
6. End with the close-out line you will email: what was revoked, deleted and handed over, to be confirmed by Anil.

## Step 3: Write the product feedback note

1. Read the field notes and decide which ones are patterns and which are one-offs. Write your decision as a short list at the top of a new file, `09-product-feedback.md`.
2. Pick one pattern. Add the heading `# Product feedback: <short title>` and the six sections: `## Problem`, `## Who has it`, `## How often`, `## Workaround`, `## Impact`, `## Suggested direction`.
3. Use only evidence from the field notes; say where each number came from.
4. Address it to Lena Fischer and end with what you can offer (for example, your mapping table structure and test cases, with no customer data).

## Step 4: Compare with the model answers

Read the model answer below and fix any gap in your documents.

## Check your work

- [ ] The handover pack names a customer owner (Anil Desai's team) and a business owner (Meera Iyer).
- [ ] It covers architecture, deploy and rollback, a runbook with three failures, monitoring, credentials with rotation, the evaluation set and known issues.
- [ ] No credential is left in your name; the test client that sat in a `.env` file is rotated.
- [ ] The exit checklist covers training, watching them run it once, access revoked, data deleted as agreed and support contacts.
- [ ] The feedback note has evidence, frequency, workaround and impact, and separates the pattern from the one-offs.

## Clean up

Nothing to clean up. Keep both files for your portfolio; everything in them is fictional.

## Model answer (key parts)

**Owner.** Anil Desai's IT platform team (engineers Rohit and Deepa) owns the integration from the start of phase one: the connector configuration and the status-mapping table, changed through Saffron's Thursday change board. Aster AI runs the assistant service and releases it through its own release process. Meera Iyer owns use in support.

**Runbook entry 1.**

```text
Failure: drafts say "status unknown" for many tickets
Signal: alert when unknown_status_rate is above 5% for 15 minutes
Likely cause: TrackOne returned codes the mapping table does not know
First steps:
  1. Filter the assistant logs on unknown_status and list the new codes
  2. Add them to the mapping table with Priya Menon's wording
  3. Re-run the golden set; release through Saffron's change process (an emergency change while drafts are affected)
If not fixed in 30 minutes: team leads tell agents to answer without drafts
Owner: Saffron IT platform team; escalate to the Aster AI support desk
```

Entry 2, webhooks stop: signal is no new drafts for 15 minutes during business hours while tickets arrive; check the webhook delivery log in HelpDesk Cloud and the signature failures; polling covers the gap. Entry 3, TrackOne errors or HTTP 429: back off and retry, check TrackOne's health with Anil's team, drafts show "status unavailable, please check TrackOne" rather than a guess.

**Credentials.** The HelpDesk Cloud API client is re-issued under a Saffron service account and the old one revoked; the webhook signing secret is rotated; the test TrackOne client is rotated because it once sat in a `.env` file; all rotations are recorded with dates.

**Exit checklist highlights.** Two training sessions (engineers; team leads), one supervised mapping-table change and rollback by Rohit, your HelpDesk Cloud and TrackOne test access revoked, the redacted ticket export and local copies deleted, pilot logs left to expire after 30 days, close-out email confirmed by Anil.

**Pattern or one-off.** Status mapping (notes 1 to 3): pattern, three customers. Hindi draft quality (note 4): possible pattern, not enough evidence yet; collect more examples before writing it up. Sign-off line (note 5): one-off, solved in the engagement.

**Feedback note.**

> **Problem.** Every logistics customer has its own shipment status codes. Each FDE hand-builds a mapping from those codes to reply wording in custom code, and it breaks silently when the customer changes a code.
>
> **Who has it.** Saffron Freight and two other logistics customers this year (three engagements).
>
> **How often.** Every engagement that reads shipment status. Two of the three had an outage when codes changed; at Saffron, 112 of 214 drafts (52%) said "status unknown" one Monday morning after change CHG-4471.
>
> **Workaround.** A mapping table in each customer's code (23 codes at Saffron), a normalisation step for case and separators added after the incident, and a custom alert on unknown values.
>
> **Impact.** About two engineering days per engagement to build and test, plus customer-visible incidents.
>
> **Suggested direction.** A configurable status normalisation and mapping step in the connector, editable by the customer's team, with an unknown-value alert built in. I can share the table structure and test cases, with no customer data.
