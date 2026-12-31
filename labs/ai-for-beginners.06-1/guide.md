# Lab: Run your first Python notebook and store a key safely

## Goal

You will create the Google Colab notebook `ai-beginners` that the Python labs share, run a few warm-up cells to get used to Python, and store a Gemini API key in Colab Secrets so your code can use it without the key ever appearing in a cell.

## Where and cost

- **Where:** Google Colab and Google AI Studio, in your web browser.
- **Time:** about 15 minutes.
- **Cost:** nothing. Colab has a free plan, and the Gemini API has a free tier with rate limits (a cap on how many requests you can send per minute and per day). No card is needed.
- **Privacy:** on the free tier, Google may use your prompts and responses to improve its products. Use only made-up data in these labs, never real customer, employee or personal details.

## Before you start

- A Google account (a personal Gmail account works).
- A desktop or laptop browser. Colab works on a phone, but typing code there is slow.

## 1. Create the notebook

1. Go to `colab.research.google.com` and sign in with your Google account.
2. In the window that opens, select **New notebook**. If no window opens, use **File > New notebook in Drive**.
3. Click the notebook name at the top left (it starts as `Untitled0.ipynb`) and rename it to `ai-beginners`. Press Enter.
4. Colab saves the notebook in your Google Drive, in a folder called **Colab Notebooks**.

A notebook is a page made of **cells**. A code cell runs Python. A text cell holds notes. To run a code cell, click inside it and press **Shift+Enter**, or click the round play button on its left. The output appears under the cell.

## 2. Run the warm-up cells

Paste each block below into its own code cell (use **+ Code** at the top to add a cell) and run it. The first run takes a few seconds while Colab starts a machine for you.

Cell 1, variables. A variable is a name that holds a value: text (a string, in quotes), a number, or `True`/`False`.

```python
name = "Asha"
days_off = 3
is_approved = False
print(name, days_off, is_approved)
```

You should see `Asha 3 False`.

Cell 2, an f-string. An f-string starts with `f` and puts values inside `{ }`. You will build prompts this way.

```python
prompt = f"Write a short, polite message from {name} asking for {days_off} days of leave."
print(prompt)
```

The output is the full sentence with `Asha` and `3` filled in.

Cell 3, a list and a loop. A list holds many items in order; a `for` loop does something for each one.

```python
teas = ["green", "black", "oolong"]
for tea in teas:
    print(f"Northwind Leaf sells {tea} tea.")
print("Number of teas:", len(teas))
```

You should see three lines, then `Number of teas: 3`.

Cell 4, a dictionary. A dictionary holds named fields, the same shape as JSON, which is how AI APIs send data back.

```python
import json

order = {"order_id": "NL-1001", "item": "green tea", "quantity": 2, "paid": True}
print(order["item"])
print(json.dumps(order, indent=2))
```

The first line prints `green tea`, then the whole dictionary is printed as indented JSON.

Cell 5, a function. A function is a named, reusable step: `def` starts it, the values in brackets are its parameters, and `return` hands back the result.

```python
def leave_request(person, days):
    return f"{person} would like to take {days} days of leave."

print(leave_request("Ben", 2))
print(leave_request(name, days_off))
```

You should see two sentences, one for Ben and one for Asha.

If a cell shows a red error, read the **last line** first: it names the problem (for example `NameError: name 'name' is not defined` means you skipped Cell 1). Run the earlier cells and try again.

## 3. Create a Gemini API key

An API key is a password for your program. It tells Google which account is calling, and your free-tier limits are counted against it.

1. Open `aistudio.google.com` in a new tab and sign in with the same Google account.
2. Accept the terms if this is your first visit.
3. Select **Get API key** (in the left menu or the dashboard), then **Create API key**. If you are asked to pick a Google Cloud project, let AI Studio create a default one or choose an existing project.
4. Copy the key with the copy button. Don't paste it anywhere except the Colab Secrets panel in the next part: not in a cell, a chat, a document or a screenshot.

The page layout in AI Studio changes from time to time. If the names differ, look for "API keys" and check the current AI Studio help pages.

## 4. Store the key in Colab Secrets

1. Back in your `ai-beginners` notebook, click the **key icon** (Secrets) in the left sidebar.
2. Select **+ Add new secret**.
3. **Name:** `GEMINI_API_KEY` (exactly this, in capitals).
4. **Value:** paste your key.
5. Turn on the **Notebook access** switch for this secret, so this notebook may read it.

Colab keeps secrets with your Google account, not inside the notebook file. If you share the notebook, the key is not shared with it.

## 5. Run the check cell

Add a new code cell, paste this and run it:

```python
from google.colab import userdata

GEMINI_API_KEY = userdata.get("GEMINI_API_KEY")
print("Key loaded. Length:", len(GEMINI_API_KEY))
```

You should see `Key loaded. Length:` followed by a number. The exact number depends on the key; what matters is that you see a length and not the key itself.

If you see an error instead:

- `SecretNotFoundError`: the name in the Secrets panel is not exactly `GEMINI_API_KEY`.
- `NotebookAccessError`: the **Notebook access** switch is off. Turn it on and run the cell again.
- Colab may also show a pop-up asking to grant the notebook access to the secret. Select **Grant access**.

Finally, add a text cell (**+ Text**) at the top of the notebook with one line, for example: `ai-beginners: my notebook for the Python and AI labs. The key lives in Colab Secrets.`

## Check your work

- All five warm-up cells ran without errors.
- The key is in Colab Secrets as `GEMINI_API_KEY`, with notebook access on, and does not appear in any cell or output.
- The check cell prints only the key's length.

Quick self-test: use **Edit > Find and replace** in the notebook and search for the first few characters of your key. It should find nothing.

## Clean up

Keep the notebook in your Google Drive and the key in Colab Secrets: the next labs use them. If you ever paste the key somewhere by mistake, delete it in Google AI Studio (**API keys**, then the delete option next to the key), create a new one and update the secret.
