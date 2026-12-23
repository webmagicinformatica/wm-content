# Licensing and ownership: public code matching, attribution and policy

You accept a twenty-line suggestion for parsing a date range. A notice appears: the code matches code in a public repository, and that repository uses a copyleft licence. Can you keep it? Do you need to credit anyone? Who decides? This page explains where licensing questions come from with AI-generated code, the controls tools and companies use, and what you should do when a match appears.

This is general information, not legal advice. Laws and vendor terms differ between countries and change over time. For decisions about your code, ask your company's legal or open-source office.

## Why licensing comes up at all

Code models are trained on large amounts of public code, much of it published under open-source licences. Most suggestions are new combinations of common patterns. Occasionally, though, a suggestion can **closely match existing licensed code**, especially for well-known functions or long blocks.

If you keep a close match, you may be copying someone's work. The licence of that work then matters, just as it would if you had copied the code from the repository yourself.

## What tools can do

Many assistants include controls for matches with public code:

- **Blocking**: the tool hides suggestions that match public code.
- **Code references**: the tool allows the suggestion but shows where the match came from, with the repository and its licence, so you can decide.

GitHub Copilot's public code policy works this way: GitHub Copilot compares suggestions with public code on GitHub, and the setting either blocks matching suggestions or allows them with code references. Individual users choose it in their GitHub Copilot settings; on business plans, an administrator can set it for the organization. Other tools offer different controls, and features change, so check what your tool offers in its current documentation.

A filter reduces the risk. It does not decide for you, and it only finds matches it can see.

## Licence obligations still apply

When code comes from somewhere, its licence comes with it. Two kinds of obligation come up most often:

| Licence type | Examples | What it usually asks |
|---|---|---|
| Permissive | MIT, BSD, Apache 2.0 | Keep the copyright and licence notice (attribution); Apache 2.0 adds notice and patent terms |
| Copyleft | GPL, AGPL | If you distribute a work that includes the code, share that work's source under the same licence |

**Attribution** means crediting the original authors, usually by keeping their copyright notice and licence text. **Copyleft** means the licence's terms carry over to works built from the code. Copyleft code inside a closed-source product can create obligations your company does not want.

## Worked example: keep, attribute or rewrite

When a match notice appears, walk through it in order:

1. **Read the notice.** Note the repository and the licence.
2. **Permissive licence, and your policy allows it?** Keep the code, and add attribution the way your policy says: for example, a comment with the source and the licence, plus the notice in your third-party licences file.
3. **Copyleft licence in a product you distribute, or a licence you don't recognise?** Don't keep it. Write your own version from the requirement, not by editing the match, or use the original library as a proper dependency if your policy allows it.
4. **Unsure?** Ask your legal or open-source office before you merge.

For the date-range parser, a simple rewrite from the requirement, using the standard library, is often the quickest safe path.

## Company policy

Individual judgement is not enough for a team. Most companies that use AI tools write a policy that covers:

- **Approved tools and plans**: which assistants may be used, and on which plans. Business plans usually add admin controls and data commitments.
- **What may be generated**: some companies keep AI tools away from certain code, such as security-critical modules or code for specific customers.
- **Disclosure**: whether to note AI assistance in pull requests or commits.
- **IP indemnity**: some vendors offer to defend customers against certain copyright claims on business plans, sometimes only when settings such as a public code filter are switched on. The terms differ and change, so your legal team should check the current terms.

Questions about licences, indemnity and ownership of generated code go to your company's legal or open-source office, not to the assistant.

## Keep provenance

**Provenance** is a record of where code came from. Where your policy asks for it, record AI assistance in the pull request description or in a commit trailer:

```bash
git commit -m "Add date range parser" --trailer "Assisted-by: GitHub Copilot"
```

The `--trailer` option adds a line at the end of the commit message. Use the trailer name your policy defines. A record like this helps reviewers today and answers questions later.

## Try it

1. Open your assistant's settings and find the option for suggestions that match public code. Note whether it blocks them or shows references.
2. Find your company's AI usage policy, or your team's guidance, and note what it says about licences and disclosure.
3. Open the licence file of an open-source project you use. Note whether it is permissive or copyleft and what it asks for.
4. In a test repository, make a commit with `--trailer "Assisted-by: <your tool>"`, then run `git log -1` to see the trailer.
5. Clean up: delete the test repository if you created one.

## Common mistakes

- Assuming that code from an assistant is automatically free of licence obligations.
- Dismissing a match notice without reading the licence.
- "Rewriting" a match by renaming variables. It is still the same code.
- Treating a public code filter as a guarantee.
- Asking the assistant for legal advice instead of your legal or open-source office.

## Key terms

- **Public code matching**: comparing a suggestion with public code to find close copies.
- **Code reference**: a notice that shows the source repository and licence of a match.
- **Permissive licence**: allows reuse with few conditions, usually attribution.
- **Copyleft licence**: requires derived works that are distributed to use the same licence.
- **IP indemnity**: a vendor's promise to defend customers against certain intellectual property claims.
- **Provenance**: a record of where code came from.
