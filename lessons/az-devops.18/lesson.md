# Azure Artifacts: feeds, views, upstream sources and package versioning

Three teams each copy the same date-handling code into their projects. A bug is fixed in one copy and lives on in the other two. Meanwhile, a public npm package your build depends on is removed, and every build fails overnight. A shared package feed with upstream sources solves both problems: teams share code as versioned packages, and the feed keeps a copy of every public package you use.

## Feeds

An **Azure Artifacts feed** is a private package registry inside Azure DevOps. One feed can hold several package types:

- **NuGet** (.NET), **npm** (JavaScript), **Maven** and **Gradle** (Java), **Python**, **Cargo** (Rust) and **Universal Packages** (any set of files).

A feed has a **scope**:

- **Project-scoped**: belongs to one project and follows that project's visibility. This is the usual choice, and only a project-scoped feed in a public project can be public.
- **Organization-scoped**: visible across the organization. It can't be made public.

Check the current pricing page for the free storage allowance and what extra storage costs.

## Upstream sources

An **upstream source** lets one feed proxy other registries: public ones such as **nuget.org**, **npmjs.com**, **PyPI** and **Maven Central**, and other Azure Artifacts feeds. Developers and pipelines point at one feed only. When someone installs a package through an upstream, the feed **saves a copy**. If the public package is later removed or the registry is down, your builds still restore it.

Saving a package from an upstream needs at least the **Feed and Upstream Reader (Collaborator)** role; a plain Feed Reader can only read what is already in the feed.

## Views

A **view** is a filtered window on a feed. Every feed has three:

| View | Contains |
|---|---|
| **@Local** | Every package published to the feed, plus packages saved from upstreams |
| **@Prerelease** | Versions you promote after early testing |
| **@Release** | Versions you promote as ready for everyone |

You **promote** a version to a view from the package page or through the REST API. Consumers who should only get tested versions point at the view, for example `octo-feed@Release`. Teams that want the newest builds use the feed itself. A view can also be used as an upstream source for another feed, which is how you share only released versions with other teams.

## Permissions

| Role | Can |
|---|---|
| **Feed Reader** | List and install packages |
| **Feed and Upstream Reader (Collaborator)** | Also save packages from upstream sources |
| **Feed Publisher (Contributor)** | Also publish and promote packages |
| **Feed Owner** | Also manage the feed, its views, upstreams and permissions |

Pipelines run as the **project build service** identity, named like `My Project Build Service (my-org)`. To let a pipeline publish, give that identity the **Feed Publisher (Contributor)** role in the feed's settings.

## Package versions are immutable

Once version `1.4.0` of a package is published, it can never be overwritten. You can **unlist** it (NuGet), **deprecate** it (npm) or **delete** it, but you can't publish a different `1.4.0`, even after deleting the first one. So every build that publishes needs a new version number. This guarantees that `1.4.0` means the same bytes everywhere.

## Worked example

A team publishes an internal npm library from Azure Pipelines to a project-scoped feed. The `.npmrc` in the repository points at the feed:

```text
registry=https://pkgs.dev.azure.com/my-org/my-project/_packaging/octo-feed/npm/registry/
always-auth=true
```

The pipeline authenticates, tests and publishes:

```yaml
steps:
- task: npmAuthenticate@0
  inputs:
    workingFile: .npmrc
- script: npm ci
- script: npm test
- script: npm publish
```

The new version lands in **@Local**. After integration tests pass, a release job or a person promotes it to **@Prerelease**, then **@Release**. Other teams install from `octo-feed@Release`, so they only ever get tested versions. Because the feed has npmjs.com as an upstream, the same `.npmrc` also restores public packages, and the feed keeps copies of them.

## Azure Artifacts or GitHub Packages

| | **Azure Artifacts** | **GitHub Packages** |
|---|---|---|
| Fits best when | Code and pipelines are in Azure DevOps | Code and workflows are in GitHub |
| Package types | NuGet, npm, Maven, Gradle, Python, Cargo, Universal Packages | npm, NuGet, Maven, Gradle, RubyGems, containers |
| Upstreams and views | Yes | No |
| Sign-in from automation | Project build service identity or Microsoft Entra ID | `GITHUB_TOKEN` with `packages: write` in GitHub Actions |

If you need Python packages, upstream caching or promotion through views, Azure Artifacts covers them. If your code, issues and workflows already live in GitHub, GitHub Packages keeps permissions in one place. For container images in Azure, teams usually use Azure Container Registry.

## Try it

1. In a test project, open **Artifacts > Create Feed**, name it `test-feed`, keep it project-scoped and tick **Include packages from common public sources**.
2. Select **Connect to feed > npm**, copy the registry line into a test folder's `.npmrc`, sign in as the page shows, and run `npm install lodash`.
3. Back in the feed, find lodash with its source shown as the upstream, and promote that version to **@Release**.
4. Clean up: delete the feed from **Feed settings**, then delete it again from the feed recycle bin so it is gone for good.

## Exam tips

- Upstream sources proxy public registries and other feeds and save a copy of what you use; saving needs the Collaborator role.
- Views (@Local, @Prerelease, @Release) share only tested versions; consumers point at `feed@Release`.
- To publish from a pipeline, give the project build service identity the Feed Publisher (Contributor) role.
- Package versions are immutable: a version number can't be reused, even after delete.
- Choose GitHub Packages when the work lives in GitHub; Azure Artifacts for Python, Universal Packages, upstreams and views.

## Key terms

- **Feed**: a private package registry in Azure Artifacts.
- **Upstream source**: another registry a feed proxies and caches.
- **View**: a filtered set of package versions in a feed, used for promotion.
- **Promote**: add a version to a view.
