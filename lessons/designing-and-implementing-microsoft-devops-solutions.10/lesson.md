# Traceability in the repository: code quality, code coverage and deep links to work

An auditor points at a line of code in production and asks three questions: why was it written, who approved it, and how was it tested? If the answer means searching chat history, you don't have traceability. In a well-run repository, the pull request that brought the line in answers all three, because it links to the work item, shows the checks that passed and reports the coverage.

## Deep links to work

Link every change to the work that asked for it. The syntax depends on where the work is tracked.

| Where the work lives | Write this in a commit message or pull request | Effect |
|---|---|---|
| Azure Boards, code in GitHub | `AB#123` | Links work item 123 to the commit or pull request |
| Azure Boards, code in GitHub | `Fixes AB#123` | Links it, and moves it to a done state when merged to the default branch |
| GitHub Issues | `#123` | Mentions issue 123 and shows the reference on the issue |
| GitHub Issues | `Fixes #12`, `Closes #12`, `Resolves #12` | Closes issue 12 when the pull request merges into the default branch |
| Azure Boards, code in Azure Repos | the pull request's **Work items** section, or `#123` in a commit message | Links the work item; the pull request can complete it on merge |

`AB#` links need the Azure Boards app for GitHub, connected to your Azure DevOps project. Branch names can carry the id too, for example `feature/123-order-export` or `fix/AB123-null-cart`, so anyone can see the item at a glance.

## Requiring links

A convention is only useful if it is enforced.

- **Azure Repos**: the branch policy **Check for linked work items** makes a pull request show a warning (Optional) or block completion (Required) until at least one work item is linked.
- **GitHub**: there is no built-in "linked issue" rule. Write a small workflow that checks the pull request for an issue reference, then add it as a **required status check** in a ruleset on `main`.

```yaml
name: linked-work
on:
  pull_request:
    types: [opened, edited, synchronize]
permissions:
  contents: read
jobs:
  linked-work:
    runs-on: ubuntu-latest
    steps:
      - name: Require an issue or work item reference
        env:
          BODY: ${{ github.event.pull_request.body }}
        run: |
          echo "$BODY" | grep -Eq '#[0-9]+' \
            || { echo "Link an issue (#12) or a work item (AB#123)"; exit 1; }
```

The body is passed through an environment variable, not pasted into the script, so text in the pull request can't run as a command.

## Quality signals on the pull request

A reviewer should see the evidence on the pull request page itself:

- **Build validation** (Azure Repos) or **required status checks** (GitHub): the build and tests must pass before merging.
- **Code scanning results**: CodeQL or another scanner reports new alerts as annotations on the changed lines. A GitHub ruleset can require code scanning results before merging.
- **Coverage**: the share of code your tests ran, shown as a summary.
- **Status checks** from other tools, such as a linter, a licence check or the linked-work check above.

## Coverage in pipelines and pull requests

In Azure Pipelines, run your tests with a coverage tool that writes a standard report such as Cobertura, then publish it:

```yaml
steps:
  - script: dotnet test --collect:"XPlat Code Coverage"
    displayName: Test with coverage
  - task: PublishCodeCoverageResults@2
    inputs:
      summaryFileLocation: '$(Agent.TempDirectory)/**/coverage.cobertura.xml'
```

The run's summary then shows coverage, and a Code Coverage tab shows the details. Azure Repos can also add a coverage status to pull requests, showing coverage for the changed lines; check the current Azure DevOps documentation for the settings file.

In GitHub Actions, write the coverage summary to the job summary (`$GITHUB_STEP_SUMMARY`) or post it as a pull request comment, and fail the job below an agreed threshold so it becomes a required check.

## Tags and permissions

Traceability also means you can find the exact code that was released, and trust that nobody changed it.

- Use **annotated tags** for releases: `git tag -a v1.4.0 -m "Release 1.4.0"`. They store the tagger, date and message.
- **Azure Repos**: the repository permission **Create tag** controls who may create tags.
- **GitHub**: **tag rulesets** target tags such as `v*` and can restrict creating, updating and deleting them.
- **Repository permissions**: Azure Repos sets security per repository and per branch (for example Contribute, Force push, Bypass policies). GitHub uses repository roles: Read, Triage, Write, Maintain and Admin, plus custom roles in organizations that support them.

## Try it

1. In a GitHub test repository, create an issue and note its number.
2. Add the workflow above as `.github/workflows/linked-work.yml` on `main`.
3. Open a pull request with no issue reference and watch the check fail; edit the description to `Fixes #<number>` and watch it pass.
4. Merge it and confirm the issue closes.
5. Clean up: delete the test branch, and remove the workflow if you don't want to keep it.

## Exam tips

- `AB#123` links GitHub commits and pull requests to Azure Boards; `Fixes AB#123` also moves the item to done on merge.
- Closing keywords such as `Fixes #12` close the issue when merged into the default branch.
- Azure Repos enforces links with the "Check for linked work items" branch policy.
- In GitHub, enforce rules such as linked issues or coverage with required status checks in a ruleset.
- `PublishCodeCoverageResults@2` publishes coverage to the Azure Pipelines run.

## Key terms

- **Traceability**: the ability to follow a change from the work item to the code, tests and release.
- **Closing keyword**: a word such as `Fixes` that closes an issue when the pull request merges.
- **Build validation**: an Azure Repos branch policy that runs a pipeline on every pull request.
- **Annotated tag**: a Git tag object with its own author, date and message.
