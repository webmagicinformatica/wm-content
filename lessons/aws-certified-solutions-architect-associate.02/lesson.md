# A safe AWS account for the labs: root MFA, an admin user, a budget and CloudShell

Someone forgets a test server for a month and finds out when the bill arrives. Someone else loses the password to the one sign-in that controls everything. Both problems are avoidable. Before you build anything, set up four things: MFA on the root user, a daily admin identity, a budget alert and AWS CloudShell.

## Which account to use

- Use a **personal account** or a **sandbox account** your employer provides for learning.
- **Never use a production account.** Labs create and delete VPCs, roles and policies, and none of that should be able to touch real workloads.
- The **AWS Free Tier changed in July 2025**: new accounts now receive credits rather than the older 12-month free offers. Details change, so check the current AWS Free Tier page. Every lab states what it costs and ends with a clean-up section; do the clean-up every time.

## Protect the root user

The root user is the email address and password you signed up with. It has complete access, including closing the account and changing billing details, and IAM policies cannot restrict it in its own account.

1. Sign in as the root user.
2. Open the account menu (your account name, top right) and choose **Security credentials**.
3. Under **Multi-factor authentication (MFA)**, choose **Assign MFA device**. A passkey or security key, or an authenticator app, are all supported.
4. Sign out and stop using root for daily work. Do not create access keys for the root user.

Keep root for the few tasks that need it, such as changing some account settings or closing the account.

## A daily admin identity

| | IAM Identity Center user | IAM user |
|---|---|---|
| Credentials | Short-lived, issued at each sign-in | Long-term password, optional long-term access keys |
| Scope | Many accounts through one sign-in portal | One account |
| When to use | Preferred, especially with AWS Organizations | Acceptable for a single lab account |

- **IAM Identity Center**: enable it, create a user, create a permission set based on `AdministratorAccess`, and assign the user to your account. You then sign in through the AWS access portal URL. On an account still on the AWS free plan, enabling an organization instance creates an organization, which upgrades the account to a paid plan; an IAM user avoids that.
- **IAM user**: in IAM, create a user with console access, attach `AdministratorAccess` (or add it to an `Admins` group that has it), and turn on MFA for that user too.

## A budget: the smoke alarm

A budget alert is a smoke alarm, not a sprinkler. It tells you about the fire; you still have to put it out.

1. Open **Billing and Cost Management > Budgets > Create budget**.
2. Choose a **Cost budget** with a **Monthly** period and a small amount, for example US$10.
3. Add alert thresholds on **actual** cost, for example 50%, 80% and 100%, each sending email to you. You can also add an alert on **forecasted** cost, which warns you before the month ends.

Important limits:

- An alert **does not stop or delete** anything. Resources keep running and keep billing.
- Billing data is not instant, so an alert can arrive some time after the spend happened.
- AWS Budgets can also run budget actions, but for the labs the habit that protects you is clean-up.

A simple cost budget with email alerts does not add to your bill; check the current AWS Budgets pricing page if you create many budgets or actions.

## One Region for every lab

Every lab uses **US East (N. Virginia), `us-east-1`**. Choose it in the **Region selector** in the console's top bar. The console shows only resources in the selected Region, so a server left running in another Region is easy to miss. If your bill shows something you cannot find, check the other Regions.

## AWS CloudShell

Choose the **CloudShell** icon (a terminal symbol) in the console's top bar. A browser-based shell opens with the AWS CLI already signed in as the identity you are using in the console.

```bash
aws sts get-caller-identity
aws configure get region
```

The first command shows your account ID and the ARN of your identity. If the ARN ends in `:root`, you are signed in as root: sign out and use your admin identity. The second shows the Region CloudShell uses, which follows the console's selection. Your home directory is kept between sessions in each Region, so saved scripts stay there.

## Worked example

Ravi opens a new account. He adds a security key as root MFA, enables IAM Identity Center, creates the user `ravi-admin` with an administrator permission set, and signs in through the access portal. He creates a US$10 monthly budget with alerts at 50%, 80% and 100%. In CloudShell, `get-caller-identity` shows an assumed-role ARN for his permission set, not root. A week later the 50% alert arrives; he finds a forgotten load balancer and deletes it.

## Try it

1. Turn on MFA for the root user and sign in as your admin identity.
2. Create the US$10 monthly cost budget with three email alerts.
3. Switch the console to `us-east-1` and open CloudShell.
4. Run `aws sts get-caller-identity` and confirm the ARN is not root.
5. Keep the budget and MFA in place; nothing here needs cleaning up.

## Exam tips

- Protecting the root user means MFA, no access keys and no daily use.
- A budget alert notifies; it does not cap spending. Questions about preventing spend need controls such as permissions, not alerts alone.
- For workforce access to several accounts, prefer IAM Identity Center over separate IAM users in each account.
- AWS Budgets tracks against a planned amount; Cost Explorer analyses past and forecast spend.

## Key terms

- **Root user**: the account owner identity with complete, unrestricted access.
- **MFA**: multi-factor authentication, a second proof of identity at sign-in.
- **IAM Identity Center**: the AWS service for workforce sign-in with short-lived credentials across accounts.
- **AWS Budgets**: a service that alerts you when cost or usage passes a threshold.
- **AWS CloudShell**: a browser shell with the AWS CLI already authenticated.
