# Functions: parameters, return values, scope and type hints

A script that started as twenty lines now has two hundred. The same parsing code appears in three places, each copy slightly different, and a fix in one copy never reaches the others. Functions solve this: you write the logic once, give it a name, and call it wherever you need it. They are also what makes code testable.

## Defining and calling a function

```python
def parse_line(line: str) -> dict[str, str]:
    """Split 'name region state' into a record."""
    name, region, state = line.split()
    return {"name": name, "region": region, "state": state}

record = parse_line("web-01 eu-west running")
```

- `def` starts a function, followed by its name and its **parameters** in brackets.
- The indented body runs only when the function is **called**.
- `return` hands a value back to the caller and ends the function. A function with no `return` returns `None`.
- The string right under the `def` line is the **docstring**: it documents the function and appears in `help(parse_line)`.

## Parameters and arguments

The names in the definition are **parameters**; the values you pass in a call are **arguments**.

```python
def check_disk(path: str, threshold: int = 80, *, verbose: bool = False) -> bool:
    ...

check_disk("/")                         # threshold uses its default, 80
check_disk("/data", 90)                 # positional argument
check_disk("/data", threshold=95)       # keyword argument: clearer
check_disk("/", verbose=True)           # verbose can only be given by name
```

- **Defaults** make parameters optional.
- **Keyword arguments** name the parameter in the call, so calls read well and don't break if the order changes.
- Parameters after a bare `*` are **keyword-only**: callers must name them. Use this for flags such as `verbose` or `dry_run`, so `check_disk("/", True)` can't mean something unexpected.
- `*args` collects any extra positional arguments into a tuple and `**kwargs` collects extra keyword arguments into a dictionary. You will see them in wrappers and libraries; use them sparingly in your own code.

## The mutable default trap

Default values are created **once**, when the function is defined, not on each call. A list or dictionary default is therefore shared by every call:

```python
def add_tag(tag, tags=[]):      # bug: one list shared by every call
    tags.append(tag)
    return tags

def add_tag(tag, tags=None):    # fix
    if tags is None:
        tags = []
    tags.append(tag)
    return tags
```

Linters warn about the shared-list pattern, and you'll see the `None` default everywhere in well-written Python code.

## Scope

Names created inside a function are **local**: they exist only while the function runs and don't clash with names elsewhere. A function can read names defined at the top of the module (**global** names), but changing them from inside a function needs the `global` keyword, and that is almost always a sign the design is off. Pass values in as arguments and return results instead. Functions that only depend on their inputs and only affect their return value are called **pure**, and they are the easiest to test and reuse.

## Type hints on functions

Hints on parameters and the return value document the contract: `def parse_line(line: str) -> dict[str, str]:`. Use `X | None` when a value may be missing: `def find_owner(tags: dict[str, str]) -> str | None:`. As with variables, Python doesn't enforce hints at run time; editors and type checkers use them to catch mistakes early.

## Small helpers: lambda

A `lambda` is a tiny unnamed function written in one expression, handy as a `key` for sorting: `sorted(records, key=lambda r: r["cpu"])`. Anything longer than one short expression deserves a proper `def` with a name.

## Designing good functions

- **One job each**, described by a verb: `parse_line`, `load_inventory`, `summarise`.
- **Inputs in, outputs out**: no hidden reads of globals, no surprise printing deep inside.
- **Short**: if you need to scroll to read a function, split it.
- **Separate decisions from side effects**: compute a report in one function, print or save it in another.

## Try it

1. Create `funcs.py` with `parse_line` from above and a function `count_by_state(records)` that returns a dictionary of counts.
2. Call both on three example lines and print the result.
3. Add a keyword-only `verbose` parameter to `count_by_state` that prints each record when true.
4. Write the buggy `add_tag`, call it twice without `tags`, and see the shared list. Then apply the fix.
5. Run `python3 -c "import funcs; help(funcs.parse_line)"` to see the docstring.
6. Clean up: delete `funcs.py`.

## Common mistakes

- Forgetting `return`, so the caller gets `None`.
- Using a list or dictionary as a default value.
- Changing global variables from inside functions instead of returning values.
- Writing one giant function that parses, decides, prints and saves.
- Passing several booleans positionally (`run(True, False, True)`); make them keyword-only.

## Key terms

- **Parameter / argument**: the name in the definition / the value in the call.
- **Default value**: the value a parameter takes when the caller leaves it out.
- **Keyword-only parameter**: one that must be passed by name, after `*`.
- **Scope**: where a name is visible; local inside a function, global at module level.
- **Docstring**: the documentation string right after `def`.
