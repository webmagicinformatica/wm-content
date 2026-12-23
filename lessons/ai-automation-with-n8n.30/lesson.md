# Sharing workflows without sharing your keys

A colleague likes your request desk and asks for a copy. You export the workflow and send the file. Did your API key go with it? Usually not. But a key typed into the wrong field, a token in a web address or a real customer's details can travel in the same file. This page shows what an export contains, what can still leak, and a short check to run before you share.

## A workflow is a JSON file

n8n stores every workflow as **JSON**, a plain-text format of names and values. That makes workflows easy to move:

- **Export JSON**, in the workflow menu (the three dots at the top of the canvas), downloads the workflow as a file.
- **Import JSON**, in the same menu, loads a workflow file from your computer. You can also copy nodes with Ctrl+C (Cmd+C on a Mac) and paste them onto any canvas, including from JSON text someone sent you.
- Import from a URL is no longer offered: download the file first, then import it.

## What the export says about credentials

A node that uses a credential refers to it only by its **name and id**:

```json
"credentials": {
  "googlePalmApi": {
    "id": "a1B2c3D4e5F6g7H8",
    "name": "Gemini account"
  }
}
```

The key itself stays encrypted inside your own n8n. It is not in the file. When someone imports the workflow into their n8n, they connect the node to a credential they create themselves.

The id is not sensitive, but the **name** might be. A credential called "Acme Ltd billing admin" tells a reader which client you work for. Name credentials by service and purpose instead, such as "Gemini account".

## What can still leak

Everything outside the credential reference is plain text, and it travels with the file.

| What | Why it leaks |
|---|---|
| A key typed into a node field or header | It was never a credential, so it is saved as text |
| An HTTP Request node imported from a cURL command | The authentication header comes along with the command |
| A URL with a token in it, such as `?token=...` | The address is saved as you typed it |
| Pinned data | Pinned test output is saved with the workflow, including real customer details |
| Sticky notes and test values | Notes often hold passwords, real email addresses or ids |
| Code node text | Anything typed into code is saved as text |

Here is the kind of thing to look for, in an HTTP Request node:

```json
"headerParameters": {
  "parameters": [
    { "name": "Authorization", "value": "Bearer my-secret-key-123" }
  ]
}
```

If you find a real key like this, deleting it from the file is not enough. Treat it as leaked: create a new key at the provider, revoke the old one, and move the new one into an n8n credential.

## A pre-share checklist

1. **Unpin** any pinned data that holds real details, in the editor, before you export.
2. Export the workflow and open the file in a text editor.
3. **Search** for `key`, `token`, `secret`, `password`, `Bearer` and `@` (the last one finds email addresses). Read each match. Some are harmless, such as a Guardrails field called `keywords` or a field name like `email`.
4. **Replace** real ids, email addresses, phone numbers and company names with examples, such as `you@example.com`.
5. Check the credential names.
6. **Import** the cleaned file once into a new workflow to make sure it still loads, then delete that copy.

## Templates and community workflows

Sharing works in the other direction too. The n8n template library and workflows shared by others are a fast way to start, but you are about to run someone else's design with your data.

- **Read it before you run it.** Open every node.
- **Check every HTTP Request node**: which address it calls and what it sends. A workflow can send your data anywhere.
- **Create your own credentials** and connect them. Never reuse a key that came inside a file.
- Test with made-up data first.

## Community nodes

Community nodes are different from templates. A template is a workflow made of nodes you already have. A **community node** is an installable package of code that adds new nodes to your n8n. n8n's documentation lists the risks: a community node can have full access to the machine n8n runs on, it can access the data in your workflows, and an update can break workflows that use it.

- Prefer **verified** community nodes. n8n checks these against its security requirements, and they appear in the nodes panel.
- Install unverified packages only from sources you trust, and only on an n8n you are willing to risk.

## Sharing on a team

Don't copy keys between people. The paid editions of n8n let you share workflows and credentials, and put them in shared **projects**, so a colleague can use a credential in a workflow without seeing its secret. Check the current documentation for what your plan includes.

## Try it

1. Open any workflow that uses a credential, and choose **Export JSON** from the workflow menu.
2. Open the file in a text editor and search for `"credentials"`. Note that you see only a name and an id.
3. Search for `key`, `token`, `Bearer` and `@`, and read each match.
4. Clean up: delete the downloaded file if you don't need it.

## Common mistakes

- Pasting an API key into an HTTP Request header instead of creating a credential.
- Exporting with pinned data from a real customer still attached.
- Deleting a leaked key from the file but not replacing it at the provider.
- Running a template without checking where its HTTP Request nodes send data.
- Installing an unverified community node on the n8n that holds your business data.

## Key terms

- **JSON**: a plain-text format of names and values, used for workflow files.
- **Export JSON / Import JSON**: the workflow menu options to save a workflow as a file and load one.
- **Credential reference**: the name and id a node uses to point at a credential.
- **Pinned data**: saved test output on a node, stored with the workflow.
- **Template**: a ready-made workflow you can copy and adapt.
- **Community node**: an installable package that adds nodes, written by someone outside n8n.
- **Verified community node**: a community node that n8n has checked against its requirements.
