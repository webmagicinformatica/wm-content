# Handover: runbooks, training and owning the exit

Three weeks after you leave Saffron Freight, the drafts stop appearing at 9 on a Monday morning. Forty agents are waiting. If the only person who knows where to look is you, on another customer's site in another city, the pilot's success turns into a support problem. A good handover makes sure someone at the customer can fix it without calling you.

## Plan the exit from the start

The exit is not the last week's job. In the first weeks, ask one question and write the answer in the scope document: **who at the customer owns this system after we leave?** It must be a named person with a team behind them, not "IT".

At Saffron, the owner is Anil Desai's IT platform team, with Meera Iyer owning how the assistant is used in support. Once you know the owner, involve their engineers early: let them review your code, sit in on deployments and join the incident call in week five. A handover is easier when the people taking over have already seen the system work and break.

## The handover pack

The handover pack is the set of documents the owner needs to run the system. Keep each part short and current.

| Part | What it contains |
|---|---|
| Architecture and data flows | One diagram: HelpDesk Cloud, the assistant service, TrackOne and the Aster AI platform, with what data moves where |
| Deploy and roll back | The exact steps to release a new version and to return to the previous one |
| Runbook | Common failures, how to spot each one, and the first steps to fix it |
| Monitoring and alerts | What is watched, where the dashboards are, who gets each alert |
| Credentials | Every secret and service account, who owns it, where it is stored and how it is rotated |
| Evaluation set | Where the golden set lives and how to re-run it after any change |
| Known issues | What does not work yet, and the agreed workarounds |

## A runbook entry

A **runbook** is a list of known failures with steps a tired person can follow at 9 a.m. on a Monday. Each entry has the same shape:

```text
Failure: drafts say "status unknown" for many tickets
Signal: alert "unknown_status_rate above 5% for 15 minutes"
Likely cause: TrackOne returned a status value the mapping does not know
First steps:
  1. Open the assistant logs and filter on unknown_status
  2. Note the new status values and compare with the mapping table
  3. Add the values to the mapping, run the golden set, redeploy
  4. If it is not fixed within 30 minutes, tell team leads to answer without drafts
Owner: Saffron IT platform team; escalate to Aster AI support
```

This entry comes straight from the week-five incident, when change CHG-4471 upgraded TrackOne and turned `IN_TRANSIT` into `in-transit`. The lasting fix was to normalise status codes (case and separators) before mapping them. Your incidents are the best source of runbook entries.

## Train the people who will run it

Documents alone are not a handover. Run training sessions for two groups:

- **The people who run it** (Anil's engineers): deploy, roll back, rotate a credential, re-run the golden set, work through each runbook entry.
- **The people who use it** (team leads and agents): what the assistant does, what it never does, how to report a bad draft.

Then **watch them do it once without you**. Ask an engineer to deploy a small change and roll it back while you only observe. Whatever they get stuck on is a gap in the pack.

## Hand over support

Tell the customer who to call at your company after the pilot: Aster AI's support desk, the hours it covers, and how to raise an urgent issue. Name your account executive, Vikram Rao, for contract questions. Then stop being the default contact: point people to the support desk even when they message you directly.

## Close out

The last step is closing your own access and the data you held:

- **Revoke your access**: your accounts, VPN, API clients created for development, and any admin rights.
- **Transfer credentials**: production secrets owned by the customer's team, not in your name, and rotated after handover.
- **Delete data as agreed**: test exports, local copies, logs you kept, in line with the data-handling note.
- **Record it in writing**: a short close-out email listing what was revoked, deleted and handed over, confirmed by the owner.

## Handover checklist

| Documents | People | Access and data |
|---|---|---|
| Architecture and data flows | Owner named and accepted | Your accounts revoked |
| Deploy and rollback steps | Operators trained | Credentials moved to the owner and rotated |
| Runbook with common failures | Users trained | Test data deleted as agreed |
| Monitoring and alerts | Watched them run it once | Close-out confirmed in writing |
| Evaluation set and known issues | Support contacts handed over | Development API clients removed |

## Try it

1. Pick a system you built or know well.
2. Write three runbook entries in the format above: failure, signal, likely cause, first steps, owner.
3. Fill in the three-column checklist for it and mark anything missing.
4. Ask a colleague or friend to follow one runbook entry without your help, and note where they stopped.
5. Nothing was created outside your notes, so there is nothing to clean up.

## Common mistakes

- **Knowledge only in your head.** If you are the only person who can fix it, it has not been handed over.
- **Credentials still in your name.** The system breaks when your account is disabled, and nobody knows why.
- **No owner named.** "IT will look after it" means nobody will.
- **Leaving without closing out.** Old access and stray data copies are security findings waiting to happen.

## Key terms

- **Handover pack**: the documents the customer's team needs to run the system without you.
- **Runbook**: known failures with signals and first steps to fix them.
- **Rollback**: returning to the previous working version.
- **Credential rotation**: replacing a secret with a new one and retiring the old one.
- **Close-out**: revoking access, deleting data and confirming both in writing at the end of an engagement.
