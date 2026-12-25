# Backstage software templates: parameters, steps, actions and golden paths

A developer opens the portal, clicks "Create", fills in a name and picks their team. A minute later they have a new repository with code, a pipeline, deployment manifests and docs, and the service already appears in the catalog with the right owner. That is a Backstage software template at work, run by the part of Backstage called the **scaffolder**.

## Templates are catalog entities

A template is an entity of `kind: Template` with `apiVersion: scaffolder.backstage.io/v1beta3`. Like any entity, it lives in a YAML file that the catalog loads from a registered location, so you version templates in Git and review changes like code.

A helpful picture: a template is a cookie cutter plus a recipe card. Every cookie has the same shape, and the user only chooses the flavour.

A template has four main parts:

| Part | What it does |
|---|---|
| `parameters` | The form the user fills in |
| `steps` | Actions that run in order |
| `output` | Links shown when the run finishes |
| skeleton | The files the template copies, kept next to `template.yaml` |

## Parameters: a form from JSON Schema

`parameters` is a list of form pages written in **JSON Schema**. The portal renders each page as a form, with validation for required fields and types. `ui:field` swaps in helper widgets:

- **OwnerPicker** lets the user choose an owning Group from the catalog.
- **RepoUrlPicker** builds a repository location, such as an organisation and repository name on GitHub.

## Steps and actions

`steps` run **actions** in order. The three most common are:

- **fetch:template** copies a skeleton folder and fills placeholders such as `${{ values.name }}` using the Nunjucks template language.
- **publish:github** creates a repository and pushes the files. There are matching actions for GitLab, Bitbucket and Azure DevOps.
- **catalog:register** registers the new component in the catalog.

Others include `catalog:write`, which writes a `catalog-info.yaml` file, and `debug:log`, which prints values while you develop a template. Each step can read the user's answers through `parameters` and earlier steps' results through `steps.<id>.output`.

## A worked example

```yaml
apiVersion: scaffolder.backstage.io/v1beta3
kind: Template
metadata:
  name: http-service
  title: HTTP service
  description: A new HTTP service on the golden path
spec:
  owner: group:platform-team
  type: service
  parameters:
    - title: About the service
      required: [name, owner]
      properties:
        name:
          title: Name
          type: string
        owner:
          title: Owner
          type: string
          ui:field: OwnerPicker
          ui:options:
            catalogFilter:
              kind: Group
    - title: Repository
      required: [repoUrl]
      properties:
        repoUrl:
          title: Repository location
          type: string
          ui:field: RepoUrlPicker
          ui:options:
            allowedHosts: [github.com]
  steps:
    - id: fetch
      name: Fetch skeleton
      action: fetch:template
      input:
        url: ./skeleton
        values:
          name: ${{ parameters.name }}
          owner: ${{ parameters.owner }}
    - id: publish
      name: Publish to GitHub
      action: publish:github
      input:
        repoUrl: ${{ parameters.repoUrl }}
    - id: register
      name: Register in catalog
      action: catalog:register
      input:
        repoContentsUrl: ${{ steps.publish.output.repoContentsUrl }}
        catalogInfoPath: /catalog-info.yaml
  output:
    links:
      - title: Repository
        url: ${{ steps.publish.output.remoteUrl }}
      - title: Open in catalog
        icon: catalog
        entityRef: ${{ steps.register.output.entityRef }}
```

The portal shows a two-page form: a name and an owner, then a repository location. When the user clicks Create, the scaffolder copies the skeleton, creates the repository, registers the component and shows two **output** links: the new repository and its catalog page.

## The skeleton holds the golden path

The template file is short. The real value is in the **skeleton** folder, which holds the golden path:

- source code for a working starter service;
- a Dockerfile and a CI workflow;
- Kubernetes manifests with sensible defaults;
- a `catalog-info.yaml` with `owner: ${{ values.owner }}`;
- an SLO spec and a `docs/` folder with an `mkdocs.yml` for TechDocs.

Every placeholder is filled when the template runs, so each new service starts complete and correct.

## Custom actions, editor and dry run

When the built-in actions are not enough, you write **custom actions** as a backend module: create a cloud account, open a ticket, request a database. Templates then call them like any other action.

To test safely, use the **template editor** in the portal: it shows the form as you edit the YAML, and its **dry run** executes the template without creating a repository or registering anything, so you can see the files it would produce.

## Day 1 and day 2

A template covers **day 1**: creating the service. It does nothing for the services already created from older versions of the skeleton. Plan **day 2** separately: keep improving the skeleton for new services, and use tools that open pull requests to existing services when a shared file such as the CI workflow or base image changes.

## Try it

1. In a local Backstage app, open the Create page and run one of the sample templates.
2. Open the template editor, load a template and change a parameter's title.
3. Use the dry run and look at the files it would create.
4. Clean up: delete any repository you created and unregister its entity.

## Common mistakes

- Putting all the golden path logic in steps instead of a clear skeleton.
- Forgetting `catalog:register`, so new services never appear in the catalog.
- Letting users type a free-text owner instead of using OwnerPicker.
- Testing templates by creating real repositories instead of using dry run.
- Treating the template as the whole path and ignoring day 2.

## Key terms

- **Scaffolder**: the Backstage feature that runs software templates.
- **Template**: a catalog entity that defines parameters, steps and output.
- **Action**: a unit of work a step runs, such as fetch:template.
- **Skeleton**: the folder of files a template copies and fills in.
- **Dry run**: running a template in the editor without creating anything.
