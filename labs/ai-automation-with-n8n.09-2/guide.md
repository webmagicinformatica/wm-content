# Lab: Export the request desk and check it holds no secrets

**Goal:** Export `Request desk` as a JSON file, prove that it holds no keys, tokens or real personal data, and check that the cleaned file imports without errors.

**Where and cost:** Your own n8n, self-hosted in Docker or the n8n Cloud trial, in your browser, plus a text editor on your computer (Notepad, TextEdit in plain-text mode, or VS Code). About 10 minutes. Nothing here calls a model or costs anything.

## Before you start

- Continue with `Request desk` as you left it after the guardrail lab.
- Have a text editor with a search function (Ctrl+F, or Cmd+F on a Mac).

## Step 1: Unpin real data and export

1. Open `Request desk`. Look for nodes with a pin icon: pinned output is saved inside the workflow and goes into the export. The form trigger may still hold the test submission you pinned when you built the form.
2. If any pinned output holds real names, emails or messages, open that node and click **Unpin** in the output panel. Made-up test data such as `test@example.com` can stay.
3. Open the workflow menu (the three dots at the top of the canvas) and choose **Export JSON**. Older menus may call it **Download**. The browser saves a file named after the workflow, such as `Request_desk.json`.

## Step 2: Search the file

1. Open the file in your text editor.
2. Search for `"credentials"`. Each match is a small block like this:

   ```json
   "credentials": {
     "googlePalmApi": {
       "id": "a1B2c3D4e5F6g7H8",
       "name": "Google Gemini(PaLM) Api account"
     }
   }
   ```

   Your id and name will differ. Note that each block holds only a credential **type**, **id** and **name**, never the key. Check that the names say nothing private, such as a client's name.
3. Now search for each of these words in turn and read every match: `key`, `token`, `secret`, `password`, `Bearer` and `@`.
4. Decide for each match whether it is harmless or a leak:
   - **Harmless:** a field or option name, such as `keywords` in the Guardrails node, the `Email` field of your form, or expressions like `{{ $json.email }}`.
   - **A leak:** an actual key or token value, an `Authorization` header with a value after `Bearer`, a web address containing `token=`, a real person's email address or phone number.
5. Expect at least one real address: your own email in the notification node (the Gmail or Send and Wait for Response step) if you used Gmail. Your Keywords list and test messages may also show up; they hold nothing private.

If you find a real key, don't just delete it. Treat it as leaked: create a new key at the provider, revoke the old one, and put the new one in an n8n credential.

## Step 3: Clean the copy you will share

1. In the text editor, replace each real email address with an example, such as `you@example.com`. Replace real phone numbers, order numbers or company names the same way.
2. Check the sticky notes too: their text is in the file under the sticky note nodes.
3. Save the file under a new name, such as `Request_desk_shared.json`. Your original workflow in n8n keeps its real settings.
4. Run the searches from Step 2 once more. Only harmless matches should remain.

## Step 4: Import the cleaned file

1. In n8n, create a new, empty workflow (**Create workflow**, or **+** next to your project's workflows).
2. Open the workflow menu and choose **Import JSON**, then select `Request_desk_shared.json`.
3. The nodes appear on the canvas. Click through a few of them: they should open without errors. Nodes that use credentials link to your existing credentials, because they are in the same n8n. On another person's n8n they would ask for a credential instead.
4. Don't publish this copy. A second published copy would answer on its own form and save rows twice.

## Check your work

- Your searches find no key, token or real personal data in `Request_desk_shared.json`.
- The cleaned copy imports into a new workflow without errors.

## Clean up

1. Delete the imported copy: open the workflow list, open the copy's menu and choose **Delete** (on some versions you first **Archive** it, then delete it).
2. Delete the downloaded JSON files from your computer if you don't need them. If you keep the shared copy, store it somewhere private.
3. Keep the original `Request desk` workflow.
