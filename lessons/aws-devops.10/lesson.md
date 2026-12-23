# Immutable vs mutable deployments on EC2: instance refresh, Elastic Beanstalk policies and storage patterns

A team deploys to twelve EC2 servers by running a script on each one. Three of them fail halfway, so now four versions of the application run behind the same load balancer, and one server has a disk full of uploads that exist nowhere else. Rolling back means running the script again, backwards, and hoping. The choice between changing servers in place and replacing them decides how painful that day is.

## Mutable and immutable

| | Mutable (in-place) | Immutable (replace) |
|---|---|---|
| What changes | Code and settings on running servers | New servers from a new image or launch template version |
| Speed | Fast, no new instances | Slower, new instances must start and warm up |
| Cost during deploy | No extra capacity | Extra capacity while old and new run together |
| Failure | Servers can end up half-updated and different | A failed new server is just thrown away |
| Rollback | Redeploy the old version onto the same servers | Send traffic back to the old servers, or relaunch from the old version |

Immutable deployments need servers that hold no unique state, which is why storage patterns matter.

## Auto Scaling instance refresh

**Instance refresh** replaces the instances in an Auto Scaling group after you change its launch template, for example to a new AMI:

- **Minimum healthy percentage** (and optionally a maximum) controls how many instances are replaced at a time.
- **Instance warmup** waits before counting a new instance as ready.
- **Checkpoints** pause at chosen percentages so you can check the new version before continuing.
- **Skip matching** leaves instances that already match the new configuration alone.
- **Auto rollback** returns to the previous launch template if the refresh fails, and **CloudWatch alarms** can trigger that rollback when errors rise.

## AWS CodeDeploy on EC2

- **In-place**: the CodeDeploy agent stops the application, installs the new revision and starts it again, on a few instances at a time (`OneAtATime`, `HalfAtATime`, `AllAtOnce` or a custom minimum of healthy hosts).
- **Blue/green**: CodeDeploy copies the Auto Scaling group (or uses instances you provide), installs the new revision, moves the load balancer to the new instances, then terminates the old ones after a wait you choose.

## AWS Elastic Beanstalk deployment policies

| Policy | How it works | Capacity during deploy | Rollback |
|---|---|---|---|
| All at once | Every instance updated together | Outage while updating | Redeploy |
| Rolling | Batches updated in turn | Reduced by one batch | Redeploy |
| Rolling with additional batch | Launches an extra batch first | Full | Redeploy |
| Immutable | New instances in a temporary Auto Scaling group | Full, double for a while | Terminate the new group |
| Traffic splitting | Canary: a share of traffic to new instances for an evaluation time | Full, extra while testing | Move traffic back |

For a full **blue/green** deployment, create a second environment and **swap environment URLs** (a CNAME swap). DNS caching means some clients keep using the old environment for a short time.

## Storage patterns that keep servers disposable

- **Amazon S3** for objects such as uploads, reports and static files, reached by every instance.
- **Amazon EFS** for a shared file system across instances and Availability Zones.
- **Amazon EBS** for one instance's block storage. It lives in one Availability Zone; protect data with snapshots. Multi-Attach exists only for specific volume types and special cases.
- Sessions in **Amazon DynamoDB** or **Amazon ElastiCache**, configuration in **Parameter Store**, and logs shipped to **CloudWatch Logs**, so nothing important lives only on an instance.

## Try it

1. In a test Auto Scaling group, create a new launch template version with a different instance tag.
2. Start an **instance refresh** with minimum healthy 50% and a checkpoint at 50%.
3. Watch the first half of the instances replaced, then continue or cancel at the checkpoint.
4. Clean up: delete the group and launch template if you created them only for this test.

## Exam tips

- "Roll out a new AMI to an Auto Scaling group with no downtime and automatic rollback": **instance refresh** with auto rollback.
- Beanstalk "full capacity during deploy at lowest cost": **rolling with additional batch**; "fastest, safest rollback": **immutable** or **blue/green with a URL swap**.
- "Traffic-based canary on Beanstalk": **traffic splitting**.
- "Shared files across instances in several AZs": **Amazon EFS**, not EBS.

## Key terms

- **Mutable deployment**: updating software on existing servers.
- **Immutable deployment**: replacing servers with new ones built from a new version.
- **Instance refresh**: an Auto Scaling feature that replaces instances to match a new configuration.
- **CNAME swap**: switching the URLs of two Elastic Beanstalk environments.
