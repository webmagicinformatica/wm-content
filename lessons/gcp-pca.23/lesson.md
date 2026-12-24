# VPC Service Controls in depth: perimeters, access levels, bridges and dry-run mode

An attacker steals a data analyst's credentials. The analyst really does have read access to the customer tables in BigQuery, so IAM lets the attacker in. The attacker then runs one query that copies the whole table into a project they control, or exports it to their own Cloud Storage bucket. Every permission check passed. IAM answers "who may use this data". It does not answer "where may this data go". **VPC Service Controls** answers the second question.

## What a service perimeter does

A **service perimeter** is a boundary drawn around a set of **projects** (and, optionally, VPC networks). You list the Google APIs it **restricts**, such as `bigquery.googleapis.com` and `storage.googleapis.com`. For those services:

- requests between resources **inside** the perimeter work as usual;
- requests that would move data **across** the boundary, in or out, are refused, even when IAM would allow them.

So the stolen credentials can still read the table from inside, but the copy to an outside project fails at the line. Perimeters are defined in an **access policy** at the organization level, so VPC Service Controls needs an organization.

## Letting trusted callers in and out

A perimeter that blocks everything would also block your own tools. Three mechanisms open precise gaps:

| Mechanism | What it allows | Example |
|---|---|---|
| **Access level** (from Access Context Manager) | Callers matching conditions such as IP range or device | Analysts on the corporate network reach BigQuery |
| **Ingress rule** | Named identities or sources reaching named services and resources inside | A pipeline's service account in a tools project writes to BigQuery |
| **Egress rule** | Identities inside reaching named resources outside | A job copies reports to one partner project |

Ingress and egress rules are the precise tool: they name the identity, the source, the service, the methods and the target resources.

## Several projects, several perimeters

- A **shared perimeter** simply puts several projects in one perimeter, so they can exchange data freely. Use it for projects that belong together, such as a data lake and its analytics project.
- A **perimeter bridge** lets projects in different perimeters talk to each other in both directions. A project can be in only one regular perimeter but in several bridges. Google now recommends ingress and egress rules over bridges for most cases, because rules are more precise.

## Rolling out safely: dry-run mode

Turning on a perimeter in one step can break pipelines you forgot about. Instead:

1. Create the perimeter in **dry-run mode**. Violations are **logged** but not blocked.
2. Watch the audit logs for dry-run violations for a few weeks, covering month-end jobs.
3. Use the **VPC Service Controls troubleshooter** with the unique ID from a violation to see which rule refused it and why.
4. Add access levels or ingress and egress rules for legitimate traffic.
5. **Enforce** the dry-run configuration.

You can also keep a dry-run configuration alongside an enforced one to test changes.

## On-premises and private access

Servers on-premises reach Google APIs over Cloud Interconnect or Cloud VPN with **Private Google Access for on-premises hosts**. Point Google API names in DNS at **restricted.googleapis.com**, which serves only APIs that VPC Service Controls supports, and advertise its address range from Cloud Router. Add an access level for the on-premises IP ranges so those calls count as trusted.

## AI and data platforms

Data platforms are where exfiltration hurts most: BigQuery, Cloud Storage, Dataflow, Dataproc and Pub/Sub can all sit in a perimeter. So can AI services, including **Gemini Enterprise Agent Platform** (formerly Vertex AI), which protects training data, models and endpoints from being copied out. Not every feature of every service is supported, so check the supported products list before you design.

## Worked example: a perimeter for a data lake

A company puts its data lake project and analytics project in one perimeter that restricts BigQuery and Cloud Storage, starting in dry-run mode:

```bash
gcloud access-context-manager perimeters dry-run create data-perimeter \
  --policy=POLICY_ID --perimeter-title="Data perimeter" \
  --perimeter-type=regular \
  --perimeter-resources=projects/111111111111,projects/222222222222 \
  --perimeter-restricted-services=bigquery.googleapis.com,storage.googleapis.com
```

The logs show one violation: a load pipeline runs in a separate tools project. An ingress rule lets just that service account call BigQuery:

```yaml
- ingressFrom:
    identities:
    - serviceAccount:loader@tools-project.iam.gserviceaccount.com
    sources:
    - resource: projects/333333333333
  ingressTo:
    operations:
    - serviceName: bigquery.googleapis.com
      methodSelectors:
      - method: "*"
    resources:
    - "*"
```

After two quiet weeks they enforce it with `gcloud access-context-manager perimeters dry-run enforce data-perimeter --policy=POLICY_ID`. An attacker's copy to an outside project is now refused.

## Try it

1. Without an organization: open the VPC Service Controls supported products page and find BigQuery, Cloud Storage and Agent Platform.
2. Optional, if you have an organization and the Access Context Manager Editor role: create a dry-run perimeter around one test project with the command above, then view it under **Security > VPC Service Controls**.
3. Clean up (optional step only): `gcloud access-context-manager perimeters delete data-perimeter --policy=POLICY_ID`. Otherwise nothing to clean up.

## Exam tips

- "Stop data being copied out even with valid credentials" points to VPC Service Controls, not IAM or firewall rules.
- Roll out with dry-run mode first, then enforce.
- A trusted pipeline outside the perimeter needs an ingress rule (or an access level), not removing the service from the perimeter.
- On-premises access to protected APIs uses Private Google Access with restricted.googleapis.com.

## Key terms

- **Service perimeter:** a boundary around projects that restricts listed Google APIs.
- **Ingress and egress rules:** precise exceptions for identities and resources crossing a perimeter.
- **Perimeter bridge:** a two-way link between projects in different perimeters.
- **Dry-run mode:** violations are logged but not blocked.
