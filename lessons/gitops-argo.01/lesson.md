# GitOps principles: declarative, versioned, pulled and continuously reconciled

A teammate fixes a production problem late at night by editing a Deployment directly in the cluster. The fix works. A week later, the pipeline deploys again from the old manifests and the problem returns. Nobody can tell what changed, who changed it, or why. GitOps is a way of working that makes this kind of surprise hard to create and easy to spot.

Think of Git as the architect's drawing, and of the GitOps agent as the site manager who keeps checking the building against the drawing. When the two differ, the site manager notices, and can put the building back the way the drawing says.

## The four OpenGitOps principles

The OpenGitOps project, part of the CNCF, describes GitOps with four principles. Learn them by name:

| Principle | What it means |
|---|---|
| **Declarative** | The desired state of the system is described as data (for example Kubernetes YAML), not as a list of commands to run. |
| **Versioned and immutable** | The desired state is stored in a way that keeps every version and a complete history. Changes create new versions; old ones are not edited in place. |
| **Pulled automatically** | Software agents pull the desired state from the source by themselves. Nobody pushes it into the system. |
| **Continuously reconciled** | Agents keep observing the actual state and keep working to make it match the desired state. |

The principles don't name a tool. Git is the most common source, which is where the name comes from, but the idea is a versioned, declarative source of truth.

## Git as the source of truth

In GitOps, the manifests in Git describe what should run. Every change is a commit, so you get several things for free:

- **History**: who changed what, and when.
- **Review**: changes go through pull requests, like application code.
- **Easy revert**: undoing a bad change is a `git revert`, and the agent applies the older state.

If someone changes the cluster by hand, Git is still right and the cluster is wrong.

## Push and pull deployments

| | Push deployment | Pull deployment |
|---|---|---|
| Who deploys | A CI/CD pipeline runs `kubectl apply` | An agent inside the cluster pulls from Git and applies |
| Cluster credentials | Stored in the pipeline | Stay inside the cluster |
| When it runs | Once, when the pipeline runs | In a loop, all the time |
| Notices manual changes | No | Yes |

In a push deployment, the pipeline needs a key to the cluster. Every system that holds that key is a way in. In a pull deployment, the agent already runs inside the cluster, so the pipeline never needs cluster credentials. Argo CD and Flux are pull-based GitOps agents.

## Drift and continuous reconciliation

**Drift** is any difference between the live cluster and the desired state in Git. A manual `kubectl edit`, a scaled Deployment or a deleted Service all cause drift.

Because the agent compares the two continuously, it detects drift soon after it happens and reports it. Depending on its settings, it can also correct the drift by applying the Git version again. A push pipeline can't do either: it only knows what it applied the last time it ran.

## Where CI ends and CD begins

GitOps does not replace CI. The work splits at Git:

1. **CI** builds the code, runs the tests, builds a container image and pushes it to a registry.
2. CI (or a person) then **updates a manifest in Git**, for example the image tag in a Deployment.
3. The **GitOps agent** sees the new commit, pulls it and deploys it to the cluster.

Many teams keep manifests in a separate configuration repository, so that application commits and deployment commits don't mix.

## Worked example: an image update

A team builds `my-org/octo-app`. CI tags a new image `1.4.0` and pushes it. It then opens a pull request that changes one line in the config repository:

```yaml
    spec:
      containers:
        - name: octo-app
          image: registry.example.com/my-org/octo-app:1.4.0
```

After review and merge, the agent notices the new commit, sees that the live Deployment still runs `1.3.0`, and applies the change. If `1.4.0` misbehaves, a `git revert` of that commit brings `1.3.0` back the same way.

## Benefits and costs

- **Benefits**: an audit trail in Git history, rollback by `git revert`, fewer cluster credentials in pipelines, and drift that is visible.
- **Costs**: you need discipline (no manual fixes that bypass Git), a repository layout that suits your teams, and a plan for **secrets**. Plain secrets must never be committed, so you need a separate approach, such as encrypted secrets or an external secret store.

## Try it

You can see drift with nothing more than `kubectl` and Git.

1. In a test cluster, save this as `web.yaml` in a new Git repository and commit it:
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: web
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: web
     template:
       metadata:
         labels:
           app: web
       spec:
         containers:
           - name: web
             image: nginx
   ```
2. Apply it with `kubectl apply -f web.yaml`. This is a push.
3. Change the cluster by hand: `kubectl scale deployment web --replicas=3`.
4. Run `kubectl diff -f web.yaml`. The output shows `replicas` differing: that is drift. A GitOps agent makes this comparison for you, all the time.
5. Clean up: `kubectl delete -f web.yaml`.

## Exam tips

- Know the four OpenGitOps principles by name: declarative, versioned and immutable, pulled automatically, continuously reconciled.
- "An agent in the cluster pulls from Git" means pull-based; "the pipeline runs kubectl apply with cluster credentials" means push-based.
- Drift is a difference between live state and desired state; continuous reconciliation is what detects it.
- In GitOps, CI builds and pushes images and updates Git; the agent does the deployment.
- Rollback in GitOps is a Git operation, such as `git revert`.

## Key terms

- **Desired state**: what the system should look like, as declared in Git.
- **Live state**: what is actually running in the cluster.
- **Drift**: a difference between live state and desired state.
- **Reconciliation**: comparing the two and acting to make them match.
- **Pull-based deployment**: an agent in the target environment fetches changes and applies them.
