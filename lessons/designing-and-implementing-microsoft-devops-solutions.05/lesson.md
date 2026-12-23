# Project documentation with AI: READMEs, change logs, release notes, licences and code owners

A new developer joins and asks three questions: how do I run this, who reviews my changes, and what changed in the last release? If the answers live in people's heads, every new joiner costs the team a day. A few standard files answer them, and AI tools can draft most of the text. Your job is to make sure what they draft is true.

## The files a repository needs

| File | Purpose |
|---|---|
| `README.md` | What the project is, how to install, run and test it |
| `CONTRIBUTING.md` | How to propose changes: branches, commit style, reviews |
| `CHANGELOG.md` | A human-readable history of notable changes per version |
| `LICENSE` | The terms under which others may use the code |
| `CODEOWNERS` | Who must review changes to which paths |
| `SECURITY.md` | How to report a vulnerability privately |

GitHub looks for these files in the repository root, in a `.github` folder or in a `docs` folder. For a README, a `.github` copy is shown first, then the root, then `docs`. The licence is usually kept in the root, where GitHub detects it and shows it on the repository page.

A typical layout:

```text
octo-app/
├── .github/
│   ├── CODEOWNERS
│   └── release.yml
├── docs/
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
└── SECURITY.md
```

## Drafting with GitHub Copilot

**Copilot Chat** in your IDE or on GitHub.com can:

- draft a README from the code, the package file and the scripts in the repository;
- explain a module so you can write accurate developer notes;
- turn a plain description of a process into a **Mermaid** diagram, which GitHub and Azure DevOps wikis render from text.

AI drafts can be wrong in confident ways: a command that doesn't exist, a setting the project never used, a version that is out of date. Run every command in the README yourself and review the whole draft before you commit it.

On GitHub.com, Copilot can also write a **pull request summary**. That helps reviewers, but a summary of one pull request is not a release note. Release notes describe what changed for users across a whole release.

## Release notes from Git history

Release notes are easiest when commits are written for them. **Conventional Commits** add a type prefix to each message:

- `feat: add order export` for a new feature;
- `fix: handle empty basket` for a bug fix;
- `docs:`, `ci:`, `refactor:` for other changes;
- `feat!:` or a `BREAKING CHANGE:` footer for a change that breaks users.

Tools can then group commits by type and suggest the next version number.

On GitHub, **automatically generated release notes** build a release description from the merged pull requests since the last release. You choose **Generate release notes** when you draft a release. A `.github/release.yml` file groups pull requests by label:

```yaml
changelog:
  exclude:
    labels:
      - ignore-for-release
  categories:
    - title: New features
      labels:
        - enhancement
    - title: Bug fixes
      labels:
        - bug
    - title: Other changes
      labels:
        - "*"
```

Pull requests labelled `enhancement` go under "New features", `bug` under "Bug fixes", and everything else under "Other changes". Anything labelled `ignore-for-release` is left out.

In **Azure Pipelines**, a script step can read `git log` between two tags and write release notes, or you can use a release notes task from the Visual Studio Marketplace. New pipelines fetch only the latest commit and no tags by default, so set `fetchDepth: 0` and `fetchTags: true` on the checkout step when a script needs the full history and the tags:

```yaml
steps:
  - checkout: self
    fetchDepth: 0
    fetchTags: true
  - script: git log --pretty=format:"- %s (%h)" v1.3.0..HEAD > release-notes.md
    displayName: Write release notes
```

## API documentation from code

Generate API documentation from the code rather than writing it by hand: an **OpenAPI** description from your web framework, or reference pages from docstrings and comments. Build it in the pipeline on every merge and publish it to a project wiki or to GitHub Pages, so it never falls behind the code.

## Licences

On GitHub, when you create a file named `LICENSE` in the web editor, a licence picker offers common templates such as MIT and Apache 2.0, with a summary of what each allows. Choose with your organization's legal guidance. A clear licence file matters later, because licence scanning tools read it, and the licences of your dependencies, to flag conflicts.

## Code owners

`CODEOWNERS` maps paths to people or teams:

```text
*               @my-org/octo-maintainers
/docs/          @my-org/docs-team
*.bicep         @my-org/platform-team
```

When a pull request touches a path, its owners are requested as reviewers automatically. The last matching pattern wins. To make their approval required, turn on **Require review from Code Owners** in branch protection or a ruleset.

## Try it

1. In a test repository, open **Add file > Create new file**, name it `LICENSE` and pick a template from the licence picker.
2. Ask Copilot Chat to draft a `README.md`, then check every command it suggests.
3. Add the `.github/release.yml` above, label two merged pull requests, then draft a release and choose **Generate release notes**.
4. Clean up: delete the draft release and, if you created one, the test repository.

## Exam tips

- Know the standard files and that GitHub looks in the root, `.github` and `docs`.
- `.github/release.yml` groups automatically generated release notes by label.
- Conventional Commits make release notes and version numbers easier to generate.
- CODEOWNERS requests reviews; branch protection makes them required.
- Review everything Copilot drafts before you commit it.

## Key terms

- **Conventional Commits**: a commit message convention with type prefixes such as `feat:` and `fix:`.
- **Release notes**: a summary of what changed for users in a release.
- **CODEOWNERS**: a file that maps paths to required reviewers.
- **Mermaid**: a text syntax that renders as diagrams in Markdown.
