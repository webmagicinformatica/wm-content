# The Backstage software catalog: entities, kinds, relations and catalog-info.yaml

At two in the morning, an alert fires for a service called `payments-sync`. Who owns it? What calls it? Which database does it use? If the answers live in people's heads, the incident gets longer. The Backstage software catalog answers those questions in one place, and it is the backbone every other Backstage feature builds on.

## What the catalog is for

The catalog answers three questions: **what do we run, who owns it, and how does it connect?** Templates register new services in it, TechDocs attaches docs to its entries, and plugins such as the Kubernetes view use it to find the right workloads.

Think of a building's directory board: every office, who works there and which corridor connects them.

## Entities

Everything in the catalog is an **entity**, described in YAML that looks much like a Kubernetes object:

- `apiVersion`: `backstage.io/v1alpha1` for the built-in kinds.
- `kind`: what sort of thing it is.
- `metadata`: `name`, `description`, `annotations`, `tags` and `links`.
- `spec`: fields that depend on the kind, such as `owner` and `lifecycle`.

## Kinds

| Kind | What it describes |
|---|---|
| **Component** | A piece of software: a service, website or library |
| **API** | An interface a component provides, such as an OpenAPI or gRPC definition |
| **Resource** | Infrastructure a component needs: a database, a bucket, a queue |
| **System** | A group of components, APIs and resources that work together |
| **Domain** | A group of systems for one business area |
| **Group** | A team or other group of people |
| **User** | A person |
| **Location** | A pointer to other descriptor files |
| **Template** | A software template for the scaffolder |

## Relations

Fields in `spec` create **relations** between entities:

- `owner` creates **ownedBy** (and the reverse, ownerOf).
- `system` creates **partOf**.
- `providesApis` creates **providesApi**; `consumesApis` creates **consumesApi**.
- `dependsOn` creates **dependsOn**, for example on a database resource.

Together, relations build a **system graph**: you can open a system and see its components, the APIs between them, the databases underneath and the team that owns each part.

## A worked example: catalog-info.yaml

Each repository holds a `catalog-info.yaml` file next to its code. This one describes a payments service:

```yaml
apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: payments-service
  description: Takes card payments for the shop
  annotations:
    github.com/project-slug: my-org/payments-service
    backstage.io/techdocs-ref: dir:.
    backstage.io/kubernetes-id: payments-service
  tags:
    - java
spec:
  type: service
  lifecycle: production
  owner: group:team-payments
  system: checkout
  providesApis:
    - payments-api
  dependsOn:
    - resource:payments-db
```

The portal turns this into an entity page: an overview card with the description and owner, tabs for docs and Kubernetes, and a relations graph showing the `checkout` system, the `payments-api` API and the `payments-db` database. The API itself is described by its own entity, often in the same file after a `---` separator:

```yaml
apiVersion: backstage.io/v1alpha1
kind: API
metadata:
  name: payments-api
spec:
  type: openapi
  lifecycle: production
  owner: group:team-payments
  system: checkout
  definition:
    $text: ./openapi.yaml
```

## Annotations connect plugins

Annotations tell plugins where to find data for an entity:

- `github.com/project-slug` links the entity to its GitHub repository, for CI status and pull requests.
- `backstage.io/techdocs-ref` tells TechDocs where the docs source is.
- `backstage.io/kubernetes-id` lets the Kubernetes plugin find the matching workloads.

Without the annotation, the plugin's tab is empty for that entity.

## How the catalog finds entities

The catalog does not scan your code by itself. It reads descriptors from:

- **Registered locations**: URLs to `catalog-info.yaml` files, added in configuration or through the portal's register page.
- **Entity providers**: for example **GitHub discovery**, which finds `catalog-info.yaml` in every repository of an organisation on a schedule, and providers that import **organisation data** (Groups and Users) from GitHub, Microsoft Entra ID or LDAP.

```yaml
catalog:
  providers:
    github:
      myOrg:
        organization: my-org
        catalogPath: /catalog-info.yaml
        schedule:
          frequency: { minutes: 30 }
          timeout: { minutes: 3 }
```

## Keep it accurate

A stale catalog loses trust fast: one wrong owner during an incident and people stop looking. To keep it accurate:

- **Generate descriptors from templates**, so new services start correct.
- **Validate them in CI**, so a broken file fails the pull request.
- **Make ownership required**, and point owners at real Groups imported from your identity provider.
- Review entities with no owner or no recent changes.

## Try it

1. Create a `catalog-info.yaml` like the one above in a test repository.
2. In a local Backstage app, open the register page and paste the file's URL.
3. Open the new entity page and check its owner and relations.
4. Clean up: unregister the entity from its page menu.

## Common mistakes

- Leaving `owner` as a person's name instead of a team Group.
- Forgetting annotations, then wondering why plugin tabs are empty.
- Registering files by hand forever instead of using discovery.
- Letting descriptors drift because nothing validates them.

## Key terms

- **Entity**: one item in the catalog, described in YAML.
- **Kind**: the type of an entity, such as Component, API or Resource.
- **Relation**: a link between entities, such as ownedBy or dependsOn.
- **Annotation**: a metadata key that connects an entity to a plugin or outside system.
- **Entity provider**: a source that feeds entities into the catalog automatically.
