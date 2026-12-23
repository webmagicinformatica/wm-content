# Project wikis: Markdown, Mermaid diagrams and publishing code as a wiki

A new developer joins and asks how a release works. The answer is in three people's heads and an old slide deck. A wiki fixes that, but only if you pick the right kind of wiki and keep it close enough to the code that it stays true.

## Two kinds of wiki in Azure DevOps

| | **Project wiki** | **Code published as a wiki** |
|---|---|---|
| Where it lives | Its own Git repository, created for the project | A folder in an existing code repository |
| How many | One per project | As many as you publish |
| Versions | One version | One per published branch, such as `release/2.0` |
| Edited through | The wiki editor | Commits and pull requests, like code |
| Best for | Team pages, onboarding, meeting notes, how we work | Product and API docs that must match a release |

- The **project wiki** is provisioned the first time you open **Overview > Wiki**. It is backed by a Git repository that you can clone, but it doesn't appear in the Repos list.
- To **publish code as a wiki**, select **Publish code as wiki**, choose a repository, a branch and a folder such as `/docs`. Add more branches later with **Publish new version**. Page order comes from a `.order` file in each folder.

Choose the project wiki for living team knowledge, and code as a wiki when the documentation should be versioned and reviewed with the code it describes.

## Markdown in wikis

Wiki pages are Markdown. The features you use most:

```markdown
[[_TOC_]]

## Release checklist

| Step | Owner |
|---|---|
| Tag the release | Release lead |
| Approve production | Product owner |

- [x] Notes drafted
- [ ] Notes reviewed

Tracked in #123. See the [deploy guide](/Operations/Deploy-guide).
```

- `[[_TOC_]]` inserts a table of contents built from the headings.
- Tables and **task lists** (`- [ ]` and `- [x]`) work as in other Markdown.
- `#123` links to work item 123 in Azure DevOps.
- Page links use the wiki path, such as `/Operations/Deploy-guide`.
- **Attachments**: drag an image or file into the editor; it is stored with the wiki.

## Mermaid diagrams

**Mermaid** turns a few lines of text into a diagram, so diagrams can be reviewed and changed like code. Azure DevOps wikis use a `::: mermaid` block:

```text
::: mermaid
graph LR
  A[Commit] --> B[Build]
  B --> C[Test]
  C --> D[Deploy]
:::
```

GitHub renders Mermaid in Markdown files, issues, pull requests and wikis with a fenced code block whose language is `mermaid` instead. The diagram text inside is the same.

Common diagram types:

- **Flowcharts** (`graph` or `flowchart`) for processes such as a release flow.
- **Sequence diagrams** (`sequenceDiagram`) for calls between services.
- **Gantt charts** (`gantt`) for a simple plan over time.

Not every Mermaid feature is supported in every renderer, so check the Azure DevOps and GitHub documentation if a diagram doesn't render.

## Documentation in GitHub

GitHub gives you two choices:

- **GitHub wiki**: each repository can have a wiki, stored in a separate Git repository. It is quick to edit in the browser, but changes don't go through pull requests.
- **Docs in the repository**: `README.md` at the root, a `/docs` folder for longer guides, and **GitHub Pages** to publish them as a website. These change through pull requests, like code.

For anything that must match the code, prefer docs in the repository.

## Keeping docs alive

Documentation goes stale when it is separate from the work. Habits that help:

- **Update docs in the same pull request** as the code change.
- Use a **CODEOWNERS** file in GitHub, for example `/docs/ @my-org/docs-team`, so the right people review docs changes. In Azure Repos, a branch policy can **automatically include reviewers** for a path such as `/docs/*`.
- **Review docs like code**: small changes, clear titles, and a reviewer who checks they are still true.

## Worked example

A team keeps team pages (onboarding, on-call rota, meeting notes) in the **project wiki**. Its API guide lives in `/docs` of the service repository, **published as a wiki** from `main` and from `release/2.0`. A `::: mermaid` flowchart shows the release flow. Docs changes come in the same pull requests as code, and a path-based reviewer policy adds the docs team.

## Try it

1. In a test project, open **Overview > Wiki** and create the project wiki.
2. Add a page with a `[[_TOC_]]`, a table, a task list and the `::: mermaid` block above. Check that the diagram renders.
3. In a repository with a `/docs` folder, select **Publish code as wiki** and choose that folder on `main`.
4. Edit a file in `/docs` through a pull request and watch the published wiki update after it merges.
5. Clean up: unpublish the code wiki and delete the test pages.

## Exam tips

- The project wiki is one per project, backed by its own Git repository; code as a wiki publishes a folder from a branch and can have several versions.
- Azure DevOps uses `::: mermaid` blocks; GitHub uses fenced code blocks with the language `mermaid`.
- `[[_TOC_]]` adds a table of contents; `#123` links a work item.
- To make docs changes reviewed by the right people, use CODEOWNERS in GitHub or automatically included reviewers in Azure Repos.

## Key terms

- **Project wiki**: the provisioned wiki of an Azure DevOps project.
- **Code wiki**: a repository folder published as a wiki, versioned by branch.
- **Mermaid**: a text syntax that renders diagrams.
- **CODEOWNERS**: a GitHub file that names required reviewers by path.
