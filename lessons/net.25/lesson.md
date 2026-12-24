# Troubleshooting cloud connectivity: a method, flow logs and the clouds' path analysers

After a routine change, your app can't reach its database. The app logs say "connection timed out". Someone suggests restarting the database, someone else wants to open all ports "to test". Guessing like this wastes hours and sometimes makes things worse. A short method, plus the tools your cloud already gives you, usually finds the cause in minutes.

Debugging connectivity is like a plumber with a leak: start at the tap and the main, test each joint in order, and don't replace pipes at random.

## The method

1. **Define the exact flow**: source, destination, port and protocol. "The app can't reach the database" becomes "`10.0.1.25` to `db.internal.example.com` on TCP 5432".
2. **Check each step in order**: name, route, filters at each hop, the listener, then the app.
3. **Change one thing at a time**, and test again after each change.

## The usual suspects, in order

1. **DNS** resolves to the wrong place: an old address, or a public address instead of a private one.
2. **A missing route**, or a route to the wrong next hop (a NAT gateway instead of a peering, or a firewall that isn't there any more).
3. **A filter**: a security group, NSG or firewall rule. For stateless filters such as network ACLs, check **both directions**.
4. **The listener**: the app listens on `127.0.0.1` or on a different port.
5. **A failing health check**, so the load balancer has no healthy target.
6. **Overlapping ranges**, so traffic goes somewhere local instead of across a peering or VPN.
7. **MTU**: small requests work, large ones hang.

## Flow logs

Flow logs record each flow's source, destination, ports, protocol, bytes and a decision:

- **AWS**: **VPC Flow Logs**, with `ACCEPT` or `REJECT` on each record.
- **Azure**: **virtual network flow logs**. The older NSG flow logs are being retired: no new ones can be created since 30 June 2025, and they stop on 30 September 2027.
- **Google Cloud**: **VPC Flow Logs** for sampled flows, and **Firewall Rules Logging** to see which rule allowed or denied a connection.

An AWS record looks like this:

```
2 123456789012 eni-0a1b2c3d4e5f60718 10.0.1.25 10.0.2.40 49152 5432 6 3 180 1766570000 1766570060 REJECT OK
```

`REJECT` means a security group or network ACL denied the flow. `ACCEPT` means the filters allowed it; it does not prove the app answered. With a stateless network ACL you may see the request accepted and the reply rejected.

## Path analysers

Path analysers read your configuration and work out whether a packet could get from A to B, **without sending any traffic**. They name the rule or route that blocks it:

- **AWS**: **VPC Reachability Analyzer** checks one path; **Network Access Analyzer** finds paths that shouldn't exist, such as internet access to a database.
- **Azure**: **Network Watcher** tools: **IP flow verify** (is this packet allowed, and by which NSG rule), **next hop** (where a packet goes next) and **connection troubleshoot** (tests a real connection from a VM).
- **Google Cloud**: **Connectivity Tests** traces a path through routes and firewall rules and reports where it stops.

## Worked case: the app can't reach the database

After a change, the app servers time out connecting to the database on TCP 5432.

- **DNS**: `dig +short db.internal.example.com` returns `10.0.2.40`, the database's private address. Fine.
- **Route**: both subnets are in the same VPC, so the local route covers them. Fine.
- **Filters**: run Reachability Analyzer from an app instance to the database on port 5432:

```bash
aws ec2 create-network-insights-path --source i-0aaa1111bbbb2222a \
  --destination i-0ccc3333dddd4444b --protocol tcp --destination-port 5432

aws ec2 start-network-insights-analysis \
  --network-insights-path-id nip-0123456789abcdef0

aws ec2 describe-network-insights-analyses \
  --network-insights-analysis-ids nia-0123456789abcdef0 \
  --query 'NetworkInsightsAnalyses[0].[NetworkPathFound,Explanations]'
```

The result is `false`, and the explanation points at the database's security group: its rule allows 5432 from an **old** app security group, not the one the new app servers use. The change replaced the group but not the rule that referenced it. You add a rule for the new group, remove the stale one, run the analysis again (now `true`), and confirm with `nc -zv db.internal.example.com 5432` from an app server.

## Write it down

- The **timeline**: what changed, when it broke, when it was fixed.
- **The check that found it**: here, the path analyser.
- **A guard** so it doesn't come back: review security group changes in your infrastructure as code, and add a connectivity test to the deployment pipeline.

## Try it

1. In the AWS console, open **VPC > Reachability Analyzer** and create a path between two instances on a port you know is open, such as 22 between two instances in the same security group.
2. Run the analysis and read the hops it lists.
3. Change the port to one that is closed, run it again, and read which component blocks it.
4. Clean up: delete both paths and their analyses. Each analysis is charged, so check the current pricing page first.

## Common mistakes

- Changing several things at once, so you don't know which one fixed it.
- Reading `ACCEPT` in a flow log as proof that the app answered.
- Forgetting the return direction through a stateless filter.
- Skipping DNS because "it's always the firewall".
- Fixing the issue without adding a guard, so the same change breaks it again.

## Key terms

- **Flow**: one conversation defined by source, destination, port and protocol.
- **Flow log**: a record of flows and whether each was allowed.
- **Path analyser**: a tool that checks reachability from configuration, without traffic.
- **Next hop**: where a route sends a packet next.
- **Guard**: a check that stops a fixed problem from coming back.
