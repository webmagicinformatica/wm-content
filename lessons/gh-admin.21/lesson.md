# Admin or GitHub Support: who fixes what, support bundles and diagnostics

A developer messages you: "I can't see the payments repository any more." Another says pushes are failing for everyone. The first is almost certainly yours to fix. The second might be a GitHub incident, a problem on your own server, or a network change. Knowing who fixes what saves hours, and sending Support the right diagnostics the first time saves days.

## Who fixes what

Most day-to-day problems come from configuration that you control. GitHub Support handles problems inside the platform itself, or problems you cannot reach as a customer.

| Usually the administrator | Usually GitHub Support |
|---|---|
| Access, roles and team membership | Platform incidents and outages |
| SSO linking: a member's identity not linked, or linked to the wrong IdP account | Suspected bugs in GitHub features |
| Policies and rulesets that block someone | Account recovery when normal recovery fails |
| Runner and workflow configuration | Restoring deleted data you cannot restore yourself |
| Licence assignment and seat questions | Billing disputes and invoice corrections |
| Most "how do I" questions from users | GitHub Enterprise Server failures beyond your own runbooks |

From GitHub's support scope: configuring your external identity provider, such as the SAML app in your IdP, is your job, not Support's. Third-party tools, your own scripts and preview features are also out of scope. If you are unsure, open a ticket and Support will tell you the next step.

## Check before you open a ticket

Two quick checks answer a surprising number of "GitHub is broken" reports.

1. **The GitHub status page** (githubstatus.com) shows active incidents on GitHub.com and GitHub Enterprise Cloud, and can send you updates. If an incident is listed, there is nothing for you to fix; tell your users and follow the updates. For GitHub Enterprise Server, the status page only covers services your server may depend on, such as GitHub Connect features; your own instance is your responsibility.
2. **Your own audit log.** Search for recent changes: a policy update, a ruleset that became active, a removed team, a revoked SSO identity. A change made yesterday often explains today's failure.

If both are clean and the problem is still not explained by your own settings, open a ticket through the GitHub Support portal (support.github.com).

## Diagnostics on GitHub Enterprise Server

On Enterprise Server, you run the appliance, so Support needs data from it. There are two kinds.

- **Diagnostics file**: a text summary of the instance: licence details, version, VM architecture, host and TLS settings, load and processes, network and authentication settings.
- **Support bundle**: the diagnostics file plus sanitised logs from the instance, such as the authentication log, the Management Console log, the exceptions log and the Git proxy log. Tokens, keys and secrets are removed from the logs. A standard bundle covers the last two days of logs; an extended bundle covers more (check the current documentation).

You can create both from the **Management Console**: sign in as a site administrator, open **Support**, then choose **Download diagnostics info** or **Download support bundle**. Or use the administrative shell over SSH on port 122:

```bash
# Diagnostics file
ssh -p 122 admin@ghes.example.com -- 'ghe-diagnostics' > diagnostics.txt

# Support bundle, downloaded to your computer
ssh -p 122 admin@ghes.example.com -- 'ghe-support-bundle -o' > support-bundle.tgz

# Or upload the bundle straight to GitHub from the instance
ssh -p 122 admin@ghes.example.com -- 'ghe-support-bundle -u'
```

Add `-x` for an **extended** bundle with more days of logs; extended bundles need SSH, because the Management Console cannot create them. Direct upload with `-u` needs outbound HTTPS from the instance to GitHub's bundle service. Otherwise, upload the file through the link Support gives you, or through the support portal. For a **cluster** or a **geo-replication** setup, use `ghe-cluster-support-bundle` instead, so the bundle collects logs from every node.

## Diagnostics on GitHub Enterprise Cloud

On Enterprise Cloud, GitHub runs the service, so there is no support bundle to generate. What helps Support is precise context:

- the **enterprise** and **organization** names, and the repository or workflow run involved;
- **exact times** with the time zone, and the affected user names;
- **request IDs** from error pages or API responses (the `x-github-request-id` response header);
- **screenshots** of the error, and a **HAR file** (a recording of the browser's network traffic) when Support asks for one. A HAR file can contain cookies and tokens, so send it only through the support portal.

## Who can open tickets

For an enterprise on GitHub Enterprise Cloud, enterprise owners and billing managers automatically have a **support entitlement**: they can open, view and comment on the enterprise's tickets. Enterprise owners can add a support entitlement for other enterprise members, for example a platform engineer who handles runner problems. Go to the enterprise **Settings > Support**, find the person and choose **Add support entitlement**. The number of entitled members depends on your support plan (check the current documentation). An entitlement does not give extra permissions inside GitHub.

## Worked example

Pushes to one repository on your Enterprise Server fail with a server error, and only that repository is affected.

1. You check the status page: no incident affecting your instance's dependencies.
2. You search the audit log for changes to that repository: none in the last week.
3. The repository's settings and rulesets look normal, and your runbook steps do not fix it.
4. You run `ghe-support-bundle -o`, open a ticket with the exact time of a failing push and the repository name, and upload the bundle to the ticket.

## Try it

1. Open githubstatus.com and sign up for updates on the services your teams use.
2. In an organization you own, open **Settings > Logs > Audit log** and search `created:>=` followed by yesterday's date (for example `created:>=2026-01-15`) to see what changed recently.
3. If you are an enterprise owner, open the enterprise **Settings > Support** page and check who holds a support entitlement.

## Exam tips

- Support bundles, `ghe-support-bundle` and `ghe-diagnostics` are **Enterprise Server only**. On Enterprise Cloud there is no bundle; you send names, times and request IDs.
- Use `ghe-cluster-support-bundle` for clustered or geo-replicated servers.
- First checks for an outage: the status page, then your audit log for recent changes.
- SSO linking, roles, policies and runner configuration are admin work; IdP configuration is outside Support's scope.
- Enterprise owners add support entitlements; owners and billing managers already have one.

## Key terms

- **Support bundle**: an archive of diagnostics and sanitised logs from an Enterprise Server instance.
- **Support entitlement**: the right to open and view an enterprise's support tickets.
- **HAR file**: a recording of browser network requests used to diagnose web interface problems.
