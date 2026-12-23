# Synthetic monitors and uptime checks

Your dashboards are green, your error rate is zero, and yet customers can't sign in. The reason: nobody can reach the service at all, so it logs no errors. Metrics that come from inside a service can't see this. You need something outside that keeps knocking on the door, the way a user would.

## Two kinds of probe

Cloud Monitoring offers two ways to test a service from outside:

| | Uptime check | Synthetic monitor |
|---|---|---|
| What it does | one request to one endpoint | a scripted journey of several steps |
| Protocols | HTTP, HTTPS or TCP | whatever your script does |
| Where it runs | Google's checkers in several regions | your script in Cloud Run functions |
| Best for | "Is it up and answering correctly?" | "Can a user sign in and check out?" |

## Uptime checks

An **uptime check** sends a request to a target on a schedule and records whether it passed.

- **Target**: a URL (host name and path), or a Google Cloud resource such as a Compute Engine instance or a load balancer service.
- **Protocol**: HTTP, HTTPS (with an option to check the certificate) or TCP (a port that accepts connections).
- **Frequency**: every 1, 5, 10 or 15 minutes.
- **Regions**: the check runs from checkers in several regions (USA, Europe, South America, Asia Pacific), and you choose at least three locations. A failure from one place can be a network blip; a failure from all of them is an outage.
- **Response validation**: the acceptable status codes, and optionally content the body must contain or match, so a page that returns 200 with an error message still fails.

Each run writes the metric `monitoring.googleapis.com/uptime_check/check_passed`, plus latency. When you create the check, the console offers to create an **alert policy** for it at the same time. A good condition fires when the check fails from more than one location for a few minutes.

```bash
gcloud monitoring uptime create shop-home \
  --resource-type=uptime-url \
  --resource-labels=host=shop.example.com,project_id=my-project \
  --protocol=https --path=/ --period=5 \
  --regions=usa-iowa,europe,asia-pacific
```

## Synthetic monitors

A **synthetic monitor** runs a test script on a schedule. You write it in **Node.js** using **Mocha** for API-style tests, or **Puppeteer** to drive a headless browser through a page. Cloud Monitoring deploys it as a **Cloud Run function** and runs it at the frequency you choose. Each run reports pass or fail, how long each step took, and logs and traces you can inspect.

The console offers templates that wrap your test with Google's synthetics SDK. The test itself is ordinary Mocha:

```javascript
const assert = require('node:assert');

it('sign-in page loads', async () => {
  const res = await fetch('https://shop.example.com/login');
  assert.strictEqual(res.status, 200);
});
```

A Puppeteer script can then type a test user's name, submit the form and wait for the account page. Synthetic monitors are a newer feature, so check the current documentation for templates, runtimes and options.

## Checking private endpoints

Public checkers can't reach a service that only has an internal address. For that, Cloud Monitoring supports **private uptime checks**: you register the endpoint in **Service Directory** and allow traffic from Google's checkers through your firewall. A synthetic monitor can reach private endpoints through the network settings of its Cloud Run function. Check the documentation for the exact roles and source ranges.

## Choosing what to probe

A `/health` endpoint that returns 200 tells you the process is running. It does not tell you that sign-in works, that the database answers, or that a payment goes through.

- Probe the **critical user journey**: the few steps that matter most to users, such as sign in, search and checkout.
- Use an uptime check on the home page or a deep health endpoint that touches real dependencies.
- Use a synthetic monitor for the journey itself, with a dedicated **test account** and test data that won't trigger real orders or emails.
- Alert on the probe as a **symptom**: it is what users experience.

## Costs and frequency

Both are billed. Uptime checks have a free monthly allotment, then a charge per execution. Synthetic monitors are charged per execution, and you also pay for the Cloud Run function that runs them. Check the current pricing page. Frequency is the main lever: a check every minute from several regions runs many more times than one every 15 minutes. Use a short interval for your most important endpoint, and longer ones elsewhere.

## Worked example: a login journey

An online shop sets up:

1. An HTTPS uptime check on `https://shop.example.com/` from three regions, every 5 minutes, that requires a 200 and the text "Sign in".
2. A Puppeteer synthetic monitor every 10 minutes with three steps: open the login page, sign in with a test user, and see the order history page.
3. Alerts on both, sent to the on-call channel.

One evening the uptime check stays green, but the synthetic monitor fails at step two. The page loads, but sign-in is broken. Without the journey, only users would have noticed.

## Try it

You need a project with any public HTTPS endpoint you own, such as a Cloud Run service. This costs very little.

1. Open **Monitoring > Uptime checks > Create uptime check**.
2. Choose **HTTPS** and **URL**, enter your host name, path `/` and check frequency **5 minutes**.
3. Select three regions, leave the response settings as they are, skip the alert and click **Test**, then **Create**.
4. After a few minutes, open the check and look at the results per region.
5. Clean up: select the check and click **Delete**.

## Exam tips

- "Detect outages before users report them" or "test from outside" points to **uptime checks**. A multi-step user flow points to **synthetic monitors**.
- An uptime check runs from several regions; alert when it fails in more than one, to avoid noise from a single location.
- For endpoints with only internal addresses, choose **private uptime checks** with Service Directory.
- Probe the critical user journey, not just `/health`.

## Key terms

- **Uptime check**: a scheduled HTTP, HTTPS or TCP request from Google's checkers in several regions.
- **Synthetic monitor**: a scheduled Node.js test (Mocha or Puppeteer) run in Cloud Run functions.
- **Critical user journey**: the sequence of steps that matters most to users.
- **Private uptime check**: an uptime check that reaches an internal endpoint through Service Directory.
