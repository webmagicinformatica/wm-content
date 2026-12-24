# Basic, predefined and custom roles, and right-sizing access with IAM recommendations

A new developer needs to restart virtual machines in one project. The quickest answer is to make them Editor. It works, and it also lets them delete databases, change firewall rules and read most of the data in the project. Choosing the right kind of role is how you give people what they need and no more.

## Three kinds of roles

| Kind | Examples | Scope of permissions |
|---|---|---|
| Basic | Owner, Editor, Viewer | Very broad, across almost every service |
| Predefined | `roles/compute.instanceAdmin.v1`, `roles/storage.objectViewer`, `roles/run.developer` | One product or one job |
| Custom | `projects/my-project/roles/labInstanceReader` | Exactly the permissions you list |

### Basic roles

**Owner**, **Editor** and **Viewer** existed before IAM. Editor can change almost everything in a project; Owner can also manage access and billing settings. They are convenient in a personal sandbox, but in shared or production projects they break **least privilege**, the rule of giving only the permissions a task needs. Avoid them, especially Editor.

### Predefined roles

Google maintains hundreds of **predefined roles**, each made for one product or job, and adds permissions to them as products gain features. Names follow `roles/<service>.<job>`, for example:

- `roles/compute.instanceAdmin.v1`: manage VMs;
- `roles/storage.objectViewer`: read objects in buckets;
- `roles/run.developer`: deploy and update Cloud Run services;
- `roles/logging.viewer`: read logs.

Find them in the IAM roles reference in the documentation, or from the command line:

```bash
gcloud iam roles list --filter="name:roles/run." --format="table(name,title)"
gcloud iam roles describe roles/run.developer
```

`describe` lists the role's permissions, so you can check exactly what you're granting.

### Custom roles

When no predefined role fits, create a **custom role** at the organization or project level with exactly the permissions you need. Things to know:

- You maintain it. When a product adds a permission, your custom role doesn't get it automatically.
- Each permission has a support level for custom roles; a few can't be used in them. `gcloud iam list-testable-permissions` shows which ones can.
- A custom role has a **launch stage** (`ALPHA`, `BETA`, `GA`, `DEPRECATED`) to tell users how settled it is.
- Project-level custom roles can only be used in that project.

## Least privilege in practice

1. Start with a predefined role that matches the job.
2. Grant it at the lowest level that works: a bucket or a project rather than a folder or the organization.
3. Grant it to a group, not to individuals.
4. Use a custom role only when even the smallest predefined role gives too much.
5. Review access regularly.

## IAM recommendations

Reviewing by hand is hard, so Google Cloud helps. **IAM role recommendations**, part of Active Assist, look at the permissions a principal actually used over the last 90 days and suggest a smaller role, or removing a role that was never used. You see them as an icon on the IAM page and in the Recommendation Hub, and you can apply one with a click. The console also has a Gemini-assisted role picker that suggests a predefined role from a plain description, such as "deploy Cloud Run services". Always check a suggestion before applying it.

## Worked example: a custom role from a predefined one

A support team needs to see VMs and their serial output but nothing else. Start from Compute Viewer and trim it:

```bash
# Copy a predefined role into a project-level custom role
gcloud iam roles copy --source="roles/compute.viewer" \
  --destination=labInstanceReader --dest-project=my-project

# Or create one with an explicit list of permissions
gcloud iam roles create vmSupport --project=my-project \
  --title="VM support" --stage=GA \
  --permissions=compute.instances.get,compute.instances.list,compute.instances.getSerialPortOutput

# Grant it to the support group
gcloud projects add-iam-policy-binding my-project \
  --member="group:support@example.com" \
  --role="projects/my-project/roles/vmSupport"
```

Notice the role name used in the binding: custom roles are named `projects/PROJECT/roles/ID` or `organizations/ORG_ID/roles/ID`.

## Try it

1. Run `gcloud iam roles describe roles/compute.viewer` and count its permissions.
2. Create the `vmSupport` custom role above in your practice project.
3. Run `gcloud iam roles describe vmSupport --project=PROJECT_ID`.
4. Open **IAM & Admin > IAM** and look for any recommendation icons.
5. Clean up: `gcloud iam roles delete vmSupport --project=PROJECT_ID`.

## Exam tips

- Avoid basic roles in production; a scenario asking for least privilege almost never wants Editor.
- Prefer predefined roles; custom roles are for when no predefined role is narrow enough, and you must maintain them.
- Custom roles live at the organization or project level, never at folder level.
- "Find and remove unused permissions" points to IAM role recommendations.

## Key terms

- **Basic role**: Owner, Editor or Viewer; broad, older roles.
- **Predefined role**: a Google-maintained role for one product or job.
- **Custom role**: a role you define with a list of permissions, at organization or project level.
- **Least privilege**: granting only the permissions a task needs.
- **IAM role recommendation**: an Active Assist suggestion to shrink or remove a role, based on use.
