# Edge threats and strategy: DDoS, the OWASP Top 10, bots and abuse

A ticketing site opens sales for a popular concert. Within minutes, the login page receives millions of requests from thousands of addresses, scrapers copy the seat map every second, and someone tries a SQL injection string in the search box. All of it arrives at the same front door. Edge security means deciding, for each kind of attack, where it is stopped and by what, before it reaches your servers.

## Two families of DDoS

A **distributed denial of service (DDoS)** attack uses many sources to exhaust a target.

| | Infrastructure layer (layers 3 and 4) | Application layer (layer 7) |
|---|---|---|
| Examples | SYN floods, UDP reflection and amplification (DNS, NTP) | HTTP floods, repeated expensive searches, cache-busting requests |
| What it exhausts | Network bandwidth, connection tables | Web servers, databases, application code |
| Looks like | Huge volumes of packets, often malformed or spoofed | Requests that look valid one by one |
| Main AWS defence | AWS Shield Standard on CloudFront, Route 53 and Global Accelerator; the scale of the AWS edge | AWS WAF rate-based rules and managed rules; CloudFront caching; Shield Advanced |

**Volumetric** attacks try to fill the pipe. **Application** attacks need far less traffic: a few thousand requests a second to an uncached search page can take down a database. Because each request looks normal, you need rules that look at behaviour (rates, fingerprints, reputation), not just packet shape.

## The OWASP Top 10 at the edge

The **OWASP Top 10** is a widely used list of the most critical web application security risks. Some classes can be reduced at the edge with AWS WAF:

- **Injection** (SQL injection, cross-site scripting): managed rule groups such as the core rule set and the SQL database rule group match common attack patterns in query strings, bodies and headers.
- **Known bad inputs**: patterns from known vulnerabilities, such as the Log4j lookup strings, are covered by the known bad inputs rule group.
- **Probing for broken access control and misconfiguration**: scanners request admin paths and backup files. Rate limits, IP reputation lists and blocks on sensitive paths make probing slower and noisier.

The edge **reduces** these risks; it does not **fix** them. Broken access control is a bug in the application's authorisation logic. A web application firewall can't know that user A must not read user B's order. Fix the code, and use the edge as an extra layer.

## Bots and abuse

Not every harmful request is an exploit:

- **Scrapers** copy content and prices.
- **Credential stuffing** tries large lists of leaked usernames and passwords against your login page.
- **Account takeover** is the result: a real customer's account now controlled by someone else.
- **Fake account creation** abuses sign-up offers.

AWS WAF has managed protections for these: **Bot Control** (identifies common and targeted bots), **Account Takeover Prevention** (checks login attempts, including against stolen credential lists), and **CAPTCHA** and **Challenge** actions that ask the client to prove it is a real browser or person. These are paid features charged by request; check the current pricing page.

## Defence at the edge

The usual design for a public web application:

1. **Amazon CloudFront in front.** Viewers connect to edge locations, not to your origin. Cached responses never reach the origin, and malformed layer 3 and 4 traffic is absorbed at the edge.
2. **AWS Shield Standard** protects every AWS customer automatically, at no extra charge, against common infrastructure attacks.
3. **AWS WAF** on the CloudFront distribution: managed rule groups, rate-based rules, bot and fraud protections.
4. **AWS Shield Advanced** for high-value applications: extra detection, response team support and cost protection.
5. **A small origin surface.** The origin accepts traffic only from CloudFront: origin access control for S3, and for a load balancer, the CloudFront managed prefix list plus a secret custom header. If attackers can reach the origin directly, the edge controls are bypassed.

## Matching controls to threats and cost

Start with what is free and structural: CloudFront, caching, Shield Standard and a locked origin. Add WAF managed rules and a rate-based rule for nearly every public app. Add Bot Control or Account Takeover Prevention only where bots or logins are a real problem, because they add per-request cost. Choose Shield Advanced when downtime is very expensive or you need expert help during an attack.

## Worked example

For the ticketing site:

- The login flood is **credential stuffing**: WAF Account Takeover Prevention on the login path, plus a rate-based rule per IP.
- The scrapers are **bots**: Bot Control with a Challenge action on the seat map.
- The SQL injection attempt is matched by the **SQL database managed rule group**, while the developers check that queries are parameterised.
- An HTTP flood on the uncached search page: a **rate-based rule** and caching where possible, with Shield Advanced because each minute of downtime loses sales.
- The origin load balancer accepts traffic only from CloudFront.

## Try it

In the console (us-east-1), open **WAF & Shield**, switch to the standard console from the navigation pane if the newer one opens (it calls a web ACL a protection pack), open **Web ACLs**, choose **Create web ACL** and step through to **Add rules > Add managed rule groups**. Read the descriptions of the core rule set, known bad inputs, SQL database, IP reputation, Bot Control and Account Takeover Prevention, and note which are free and which are paid. Then choose **Cancel**; nothing is created, so there is nothing to clean up.

## Exam tips

- Layer 3 and 4 floods against CloudFront or Route 53 are handled by **Shield Standard** automatically; layer 7 floods need **WAF rate-based rules** (and Shield Advanced for extra help).
- Credential stuffing points to **WAF Account Takeover Prevention**; generic bots to **Bot Control**.
- If the origin is publicly reachable, attackers can **bypass** CloudFront and WAF; lock the origin to CloudFront.
- A WAF does not fix broken access control in the application.

## Key terms

- **DDoS**: an attack from many sources that exhausts a target.
- **Volumetric attack**: floods bandwidth or connections at layers 3 and 4.
- **OWASP Top 10**: a widely used list of critical web application risks.
- **Credential stuffing**: automated login attempts with leaked username and password pairs.
- **Origin**: the server or bucket behind CloudFront that holds the real content.
