# Azure Web Application Firewall on Application Gateway and Front Door: rule sets, modes, custom rules and bot protection

An online shop sees three kinds of bad traffic in one week: a script hammering the login page, requests with SQL injection in the search box, and scrapers copying the whole catalogue. A network firewall can't tell these from normal HTTPS. **Azure Web Application Firewall (WAF)** inspects each HTTP request and decides whether it reaches your application.

## Where the WAF runs

| | **Azure Application Gateway** | **Azure Front Door** |
|---|---|---|
| Scope | Regional, in your virtual network | Global, at Microsoft's edge |
| SKU | **WAF_v2** | **Premium** for managed rule sets and bot protection; **Standard** supports custom rules only |
| Typical use | Apps in one region, internal or private back ends | Global apps, CDN, protection close to the user |

Azure CDN Standard from Microsoft (classic) retires on 30 September 2027; WAF policies for those profiles move to Front Door Standard or Premium. Both Application Gateway and Front Door use a **WAF policy** resource that you associate with the gateway, a listener, a path, or a Front Door endpoint.

## Managed rule sets

Managed rules are maintained by Microsoft and protect against the common attack categories: SQL injection, cross-site scripting, local and remote file inclusion, remote command execution, PHP and Java attacks, protocol attacks.

- **Default Rule Set (DRS) 2.2** is the recommended version on both platforms. It's based on OWASP Core Rule Set (CRS) 3.3.4 plus rules from Microsoft Threat Intelligence. DRS 2.1 is still usable.
- **OWASP CRS 3.2** is a legacy rule set on Application Gateway; older CRS versions have support end dates. Upgrade to DRS 2.2.
- DRS 2.x uses **anomaly scoring**: each matching rule adds points by severity (Critical 5, Error 4, Warning 3, Notice 2). At a total of **5 or more**, the WAF takes the anomaly action. One Critical match is enough; one Warning match isn't.
- By default DRS 2.2 runs at Paranoia Level 1; Paranoia Level 2 rules are off until you enable them.
- Changing the rule set version resets your rule customisations, so record them first.

## Detection and prevention

- **Detection mode** logs matches but lets requests through. New policies start here.
- **Prevention mode** blocks requests that reach the anomaly threshold (or match a blocking custom rule) and returns a 403 or a custom response.

## Custom rules

Custom rules are your own, and they're **evaluated before managed rules**, in priority order. An **Allow** action in a custom rule skips the remaining rules. Match conditions can use:

- **IP address**: allow or block lists.
- **Geo-filtering**: by country or region.
- **Request properties**: URI, headers, query string, body, method, cookies.
- **Rate limiting**: count requests per client IP (or other key) in a time window, for example 100 requests per minute to `/login`.

## Bot protection

The **Bot Manager rule set** (1.0 and 1.1) uses Microsoft threat intelligence to classify bots as **good** (search engines), **bad** (known malicious IPs) or **unknown**, with actions allow, block or log. On Front Door it needs Premium.

## Fixing false positives

Legitimate requests sometimes match a rule (a password containing SQL-like characters, a JSON body with HTML). Don't switch the WAF off. Instead:

- Add an **exclusion** so a specific request attribute (a header, cookie, query argument or body field) isn't inspected by a rule or rule group.
- **Override** a single rule: disable it, or change its action to Log.
- On Application Gateway, use **per-site** and **per-URI** policies so one app's exceptions don't weaken another.

## Logs and tuning

Send WAF logs (`ApplicationGatewayFirewallLog` or `FrontDoorWebApplicationFirewallLog`) to Log Analytics and use the **WAF workbook**. The tuning workflow:

1. Start in **Detection** mode with DRS 2.2.
2. Watch logs for matches on legitimate traffic; identify the rule ID and the matched field.
3. Add exclusions or rule overrides.
4. Switch to **Prevention**, and keep watching.

## Locking the origin

A WAF in front of an app only helps if attackers can't go around it:

- For App Service behind Front Door, allow only the **AzureFrontDoor.Backend** service tag and check the **X-Azure-FDID** header.
- With Front Door Premium, use **Private Link origins**, so the origin isn't public at all.
- For Application Gateway, keep back ends private and use **Azure DDoS Protection** on the gateway's virtual network for network-layer attacks.

## Worked example

Contoso puts its shop behind Front Door Premium:

```bash
az network front-door waf-policy create -g rg-web -n wafcontoso \
  --sku Premium_AzureFrontDoor --mode Detection

az network front-door waf-policy managed-rules add -g rg-web \
  --policy-name wafcontoso --type Microsoft_DefaultRuleSet \
  --version 2.2 --action Block

az network front-door waf-policy managed-rules add -g rg-web \
  --policy-name wafcontoso --type Microsoft_BotManagerRuleSet --version 1.1
```

Then a custom rate-limit rule allows 100 requests per minute per IP to `/login`. After a week in Detection mode, the logs show rule 942430 matching a search parameter; Contoso adds an exclusion for that argument and switches to Prevention. Now the login flood hits the rate limit, the injection attempts reach the anomaly threshold and are blocked, and normal shoppers pass through.

## Try it

1. Create a Front Door Standard profile and a WAF policy (Standard supports custom rules). Front Door has charges; check the current pricing page.
2. Add a custom rule that blocks requests with a query string containing `blockme`.
3. Associate the policy with the endpoint, then request `/?q=blockme` and see the 403.
4. Clean up: delete the resource group.

## Exam tips

- Global edge protection: **Front Door**; managed rules and bots need **Premium**. Regional: **Application Gateway WAF_v2**.
- **Custom rules run before managed rules.**
- **Detection** logs only; **Prevention** blocks.
- Fix false positives with **exclusions** or rule overrides, not by disabling the WAF.
- Rate limiting is a **custom rule** type.

## Key terms

- **DRS**: Default Rule Set, Microsoft's managed WAF rule set.
- **Anomaly score**: points from matched rules; 5 or more triggers the action.
- **Exclusion**: a request attribute the WAF skips when evaluating a rule.
