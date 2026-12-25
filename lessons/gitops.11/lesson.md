# ApplicationSets in depth: Go templates, pull request previews and progressive syncs

A developer opens pull request 41 and asks for a place to try it before merging. Another opens pull request 42 an hour later. Someone also renamed a folder last week, and the ApplicationSet that generated production apps from folder names quietly deleted three of them. This lesson covers the ApplicationSet features that handle both: generators that follow pull requests and repositories, and the settings that stop a generator from doing damage.

Think of an ApplicationSet as a mail merge for clusters: one letter template, many addresses, and a rule for which addresses get the letter first.

## Go templates

Set `goTemplate: true` to use Go templates (`{{ .name }}`) instead of the older simple placeholders. You get functions such as `lower`, `replace` and `default`, and nested values like `{{ .path.basename }}`. Add `goTemplateOptions: ["missingkey=error"]` so a typo in a parameter name fails instead of rendering an empty string.

```yaml
spec:
  goTemplate: true
  goTemplateOptions: ["missingkey=error"]
  template:
    metadata:
      name: 'web-{{ .env | lower }}'
```

## templatePatch

A template must be valid YAML for every element, so it can't easily say "add an automated sync policy only for dev". `templatePatch` is a string, rendered with Go templates and then merged into each generated Application, so it can contain `if` blocks:

```yaml
  templatePatch: |
    {{- if .autoSync }}
    spec:
      syncPolicy:
        automated:
          prune: true
    {{- end }}
```

## The pull request generator

```yaml
  generators:
    - pullRequest:
        github:
          owner: my-org
          repo: web
          tokenRef:
            secretName: github-token
            key: token
          labels: ["preview"]
        requeueAfterSeconds: 300
  template:
    metadata:
      name: 'web-pr-{{ .number }}'
    spec:
      source:
        targetRevision: '{{ .head_sha }}'
      destination:
        namespace: 'web-pr-{{ .number }}'
```

- It creates one Application per open pull request (here, those labelled `preview`), with parameters such as `number`, `branch` and `head_sha`.
- When the pull request is merged or closed, the Application disappears, and so does the preview environment.
- Providers include GitHub, GitLab, Bitbucket, Azure DevOps and Gitea. By default the generator polls every 30 minutes; set `requeueAfterSeconds` (300 in the example) or add a webhook to react faster.

## The SCM provider generator

The SCM provider generator lists **repositories** in an organization (GitHub, GitLab and others) and makes one Application per repository that matches a filter, for example every repository that contains a `deploy/` folder. New services get deployed as soon as their repository has the folder.

## Safety settings

A generator that suddenly returns fewer elements, because of a renamed folder, a removed label or a temporary API error, would delete the matching Applications, and with them their resources. Two settings protect you:

- `syncPolicy.applicationsSync` limits what the ApplicationSet controller may do to Applications: `create-only`, `create-update`, `create-delete`, or full sync (the default). `create-update` never deletes an Application.
- `syncPolicy.preserveResourcesOnDeletion: true` keeps the Kubernetes resources running even when a generated Application is deleted.

Use them for anything that generates production applications.

## Progressive syncs

With `strategy.type: RollingSync`, the ApplicationSet updates its Applications in **steps** chosen by label: for example all `env: dev` apps first, then `staging`, then `prod`. Each step waits until the previous step's applications are healthy. A step can set `maxUpdate` to update only some at a time. Progressive syncs must be enabled on the ApplicationSet controller, and Argo CD 3.6 added metrics for them.

```yaml
  strategy:
    type: RollingSync
    rollingSync:
      steps:
        - matchExpressions:
            - {key: env, operator: In, values: [dev]}
        - matchExpressions:
            - {key: env, operator: In, values: [staging]}
        - matchExpressions:
            - {key: env, operator: In, values: [prod]}
          maxUpdate: 50%
```

## Who may create ApplicationSets

An ApplicationSet can generate Applications in **any** project, so being allowed to create one is close to being an admin. Keep ApplicationSets to platform admins, or, if you enable ApplicationSets in other namespaces, restrict which projects and source repositories they may use.

## Worked example

A team adds the pull request generator with the `preview` label. Pull request 41 gets `web-pr-41` in namespace `web-pr-41`; pull request 42 gets `web-pr-42`. When 41 is merged, its Application and namespace go away within a few minutes. The production ApplicationSet uses `applicationsSync: create-update`, so when someone renames a folder, the old production Application stays and the team sees the problem in review instead of in an outage.

## Try it

1. Change an existing ApplicationSet to `goTemplate: true` with `missingkey=error`, and misspell a parameter to see the error in its status.
2. Add a `templatePatch` that sets automated sync only when a `autoSync` value is true in a list element.
3. Set `applicationsSync: create-update`, remove an element, and check the Application is kept.
4. Clean up: delete the test ApplicationSet with `kubectl delete applicationset <name> -n argocd`.

## Common mistakes

- Plain templates with typos that render empty names.
- Generating production apps with the default policy, so one bad change deletes them.
- Letting every team create ApplicationSets.
- Preview environments with no cleanup of the data they create.

## Key terms

- **Go template:** the template language for ApplicationSets, turned on with `goTemplate: true`.
- **templatePatch:** a templated patch merged into each generated Application.
- **Pull request generator:** makes one Application per open pull request.
- **Progressive sync (RollingSync):** updates generated Applications in labelled steps.
