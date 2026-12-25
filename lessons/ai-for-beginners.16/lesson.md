# Python in 10 minutes for AI beginners

You open a notebook someone shared, and it is full of lines like `prompt = f"Summarise: {text}"`. You don't want to become a programmer. You just want to read this, change one thing and run it. The good news: the Python used to call AI models is a small set of ideas. Here they are, in the order you'll meet them.

## Google Colab: Python in your browser

**Google Colab** runs Python notebooks in your browser, with a free Google account and nothing to install. A notebook is like a recipe card where each step can be cooked and tasted before the next.

- A **code cell** holds Python. Run it with **Shift+Enter** and the output appears underneath.
- A **text cell** holds notes and headings.
- Cells share what they create: a variable made in one cell can be used in the next, as long as you ran the first one.

## Variables and types

A **variable** is a name for a value. The `=` sign stores the value.

```python
name = "Asha"          # a string: text inside quotes
days = 12              # a number
approved = True        # True or False
print(name, days, approved)
```

An **f-string** puts values inside text. Put `f` before the quotes and the variable name inside curly brackets. This is how you build prompts:

```python
topic = "annual leave"
prompt = f"Explain our {topic} rules in three sentences for a new employee."
print(prompt)
```

## Lists, dictionaries and loops

A **list** holds many items in order, inside square brackets. A **loop** does something for each item:

```python
messages = ["Where is my order?", "Great service, thank you", "My parcel arrived broken"]
for m in messages:
    print("Message:", m)
```

The indented line runs once for every message. Indentation (the spaces at the start of the line) is how Python knows what is inside the loop.

A **dictionary** holds named fields, inside curly brackets. It has the same shape as JSON, the format AI APIs often return:

```python
import json

invoice = {"vendor": "Northwind Leaf", "currency": "INR", "total": 1250.0}
print(invoice["vendor"])
print(json.dumps(invoice, indent=2))
```

`invoice["vendor"]` reads one field. `json.dumps` prints the whole dictionary as JSON.

## Functions

A **function** is a named recipe you can reuse. `def` starts it, the **parameters** in brackets are its inputs, and `return` gives back the result:

```python
def make_prompt(text, reader):
    return f"Summarise this for {reader} in two sentences:\n{text}"

print(make_prompt("The office closes early on Friday.", "new staff"))
```

You call a function you wrote the same way you call one from a package: its name, then brackets with the inputs.

## Packages

A **package** is code someone else wrote and published. In a notebook cell, install it with `pip`, then `import` it:

```python
%pip install -q -U google-genai
```

```python
from google import genai
```

The first cell installs the Gemini package; the second makes it available. Calling a model with it comes a little later, once you have an API key stored safely.

## Reading an error message

Errors are normal. Python prints a **traceback**, a list of where things went wrong. **Read it from the last line up**: the last line says what happened.

```python
invoice = {"vendor": "Northwind Leaf", "total": 1250.0}
print(invoice["date"])
```

The last line of the output is `KeyError: 'date'`. That means the dictionary has no field called `date`. The lines above it show which line of your cell caused it.

Common ones: `NameError` (a variable you didn't create, or a cell you didn't run), `SyntaxError` (a missing bracket or quote), `IndentationError` (spaces at the start of a line are wrong), `KeyError` (a missing dictionary field).

## Let AI help, then check

Paste a line of code or an error into an assistant and ask: "Explain this line in plain English" or "Why does this error happen, and how do I fix it?". Then run the fixed code yourself. The notebook, not the assistant, tells you whether it works.

## Worked example: prompts for a list of messages

```python
def make_prompt(message):
    return f"Label this customer message as complaint, question or praise:\n{message}"

messages = ["Where is my order?", "My parcel arrived broken"]
for m in messages:
    print(make_prompt(m))
    print("---")
```

This builds one prompt for each message. Later, instead of printing the prompt, you will send it to a model.

## Try it

1. Open Google Colab and create a new notebook.
2. Run the variables cell and the f-string cell; change the topic and run again.
3. Run the list loop; add a fourth message.
4. Run the dictionary cell, then ask for `invoice["date"]` and read the error from the last line up.
5. Write a function `make_prompt` with your own wording and call it.
6. Clean up: nothing to clean up. Keep the notebook in your Google Drive if you want it later.

## Common mistakes

- Running a cell that uses a variable before running the cell that creates it.
- Forgetting the `f` before an f-string, so `{topic}` is printed as it is.
- Mixing up indentation inside a loop or function.
- Reading the top of a traceback instead of the last line.

## Key terms

- **Notebook**: a page of code and text cells you run one at a time.
- **Variable**: a name for a value.
- **f-string**: text with values inserted inside curly brackets.
- **List** and **dictionary**: many items in order, and named fields.
- **Loop**: code that runs once for each item.
- **Function**: a named, reusable piece of code with inputs and a result.
- **Package**: published code you install with pip and import.
- **Traceback**: Python's error report; read it from the bottom.
