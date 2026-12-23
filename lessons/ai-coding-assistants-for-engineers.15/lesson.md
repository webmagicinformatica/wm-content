# AI code review bots: what they catch and what they miss

You open a pull request, and a minute later an AI reviewer has left three comments. One points out that a bare `except` hides every error. One suggests renaming a variable from `f` to `file`. One says, with full confidence, that you should replace `Decimal` with `float` for money. The first is a real bug. The second is noise. The third is wrong.

An AI reviewer is a fast first pass. Used well, it catches simple problems before a human spends time on them. Used badly, it adds noise, or it gets obeyed when it is wrong.

## The options

Several tools can review a pull request. Names and plans change, so check each tool's current documentation:

- **GitHub Copilot code review.** You can request Copilot as a reviewer on a pull request, and on paid plans you can set up automatic reviews, for example for every new pull request in a repository. Copilot leaves its review as comments, often with a suggested change you can apply. By default, its review does not count toward required approvals. Admins can turn on Copilot approvals, so that an approving review from Copilot satisfies the required-approval rule like a teammate's would; if your rule is that a person approves, leave that off.
- **Bugbot in Grok Build (formerly Cursor).** Reviews pull requests and flags likely bugs; it is billed by usage. Check the current pricing page.
- **OpenAI Codex review.** Codex can review pull requests and local changes.
- **An agent in CI.** You run a terminal agent in non-interactive mode in a workflow, for example in GitHub Actions, with a review prompt and read-only permissions, and it posts its findings as a comment.

Review usage counts against your plan's allowance like other AI features. Check the current plan documentation for what is included.

## What they catch well

AI reviewers are good at problems you can see in the diff itself:

- obvious bugs, such as an off-by-one loop or a wrong variable;
- missing checks for `None`, empty input or a failed call;
- typos in names, messages and comments;
- inconsistent naming and style;
- simple security smells: string-built SQL, a hard-coded key, `shell=True`, a bare `except`.

They are tireless. They read every line of a large diff with the same attention, which humans find hard to do.

## What they miss

They see the diff and some context around it. They don't know what your team agreed in a meeting or what the customer asked for. So they miss:

- **Whether this is the right change.** Code can be correct and still solve the wrong problem.
- **Product and business rules.** A discount applied before tax instead of after looks fine to a reviewer that doesn't know the rule.
- **Architecture.** Whether the change fits where the system is going, or adds a second way of doing something.
- **Cross-service effects.** A changed field name that breaks another service, a migration that locks a busy table.

These are exactly the questions a human reviewer is for.

## Noise and confident wrong answers

AI review comments come in three kinds:

| Kind | Example | What to do |
|---|---|---|
| Useful | "The bare `except` hides the `TypeError` from the call above." | Fix it |
| Noise | "Consider renaming `f` to `file`." | Ignore or resolve it |
| Wrong | "Use `float` instead of `Decimal` for prices." | Reject it, and say why if others will read it |

The wrong ones are the risk. They are written in the same calm, certain tone as the useful ones. Triage each comment; don't obey it. If you can't tell whether a comment is right, check the documentation or write a test, as you would for any other AI output.

## In addition, never instead

AI review is one more check, added to the ones you already have:

- **Human review stays required.** Use branch protection or rulesets so a pull request needs an approval from a person before it merges. By default, Copilot's review does not count toward that rule. Keep it that way unless your team has decided otherwise: the bot can't judge intent, business rules or architecture.
- **Required checks stay required.** Tests, linters and security scanners run on every pull request, whatever the AI reviewer said.
- **Someone owns the merge.** The person who approves is accountable for the change. A bot can't be.

A clean AI review is not evidence that a change is safe. It only means the bot found nothing it recognised.

## Teach it your rules

AI reviewers read instruction files, so you can tell them what matters in your project. For GitHub Copilot code review, the repository's `.github/copilot-instructions.md` and path-specific `.github/instructions/*.instructions.md` files apply. Other tools have their own files or settings; check their docs.

```markdown
## Code review
- Money is Decimal and goes through money(); flag any float used for prices.
- Flag bare `except:` and `except Exception` that hide errors.
- Don't comment on formatting; the formatter handles it.
```

The last line is as important as the first two: telling the reviewer what to skip cuts noise.

## Try it

1. Open your lab repository, or any small repository of your own, in Visual Studio Code with GitHub Copilot Chat.
2. Open a file you changed recently. In the Chat view, choose **Ask** mode, add the file as context with `#` and its name, and ask: "Review this file as a strict reviewer. List each problem with the line and why it matters."
3. Label each comment useful, noise or wrong. For anything you can't decide, check the documentation or run the code.
4. Add a short **Code review** section to your instruction file, like the example above, and ask again in a new chat. Compare the two reviews.
5. If your plan includes Copilot code review on GitHub, open a pull request and choose **Copilot** under **Reviewers** to see the same thing on the pull request page.
6. Clean up: if you only wanted to experiment, undo the review section with `git restore` on the instruction file, and close any test pull request without merging.

## Common mistakes

- Applying every suggested change without reading it.
- Treating a review with no comments as approval.
- Turning off human review because "the bot already looked".
- Letting a noisy reviewer run without instructions, until everyone ignores it, including its useful comments.

## Key terms

- **AI code review**: an automated review of a pull request by a model, posted as comments.
- **Triage**: sorting findings into useful, noise and wrong before acting on them.
- **False positive**: a reported problem that isn't a real problem.
- **Required review**: a branch protection rule or ruleset that blocks merging until a person approves.
