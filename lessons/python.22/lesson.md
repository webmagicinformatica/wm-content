# Modelling data with dataclasses and Pydantic

A script reads a list of repositories from an API and passes each one around as a dict. Deep inside a report function, someone writes `repo["stars"]` when the key is really `stargazers_count`. The script runs for a while, then crashes with a `KeyError` far from where the data came in. Another day, a count arrives as the text `"42"` and quietly breaks a sort. Typed **models** catch these problems once, at the edge, with a clear message.

## Why models instead of loose dicts

Dicts are flexible, but they don't know which keys should exist or what type each value has. Mistakes surface late and far from their cause. A model is like a customs check at the border: data is inspected once on the way in, so nothing suspicious wanders around the rest of your program.

A model gives you:

- named, typed **fields** your editor can autocomplete and a type checker can verify;
- **defaults** for optional values;
- with Pydantic, **validation and conversion** of incoming data, with a clear error listing every problem.

## dataclasses: records from the standard library

The `dataclasses` module writes the boring parts of a class for you (`__init__`, `__repr__` and equality) from annotated fields:

```python
from dataclasses import dataclass, field, asdict

@dataclass(frozen=True)
class Server:
    name: str
    cpus: int = 2
    tags: list[str] = field(default_factory=list)

s = Server("web-01", 4)
print(s)          # Server(name='web-01', cpus=4, tags=[])
print(asdict(s))  # {'name': 'web-01', 'cpus': 4, 'tags': []}
```

- `frozen=True` makes instances read-only, which is good for records that should not change.
- Mutable defaults such as lists need `field(default_factory=list)`.
- **Dataclasses do not validate.** `Server("web-01", "four")` is accepted; the type hint is only documentation, unless a type checker reports it.

## Pydantic: validation at the edges

**Pydantic** (version 2) is a third-party library that checks and converts data against a model. Add it with `uv add pydantic`.

```python
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError

class Owner(BaseModel):
    login: str

class Repo(BaseModel):
    name: str
    stars: int = Field(alias="stargazers_count", ge=0)
    language: str | None = None
    archived: bool = False
    pushed_at: datetime
    owner: Owner
```

- **Type conversion**: `"42"` becomes the integer `42`, and an ISO date string becomes a `datetime`. Values that can't be converted are errors.
- **Optional fields**: `str | None = None` may be missing or null.
- **Constraints**: `Field(ge=0)` rejects negative numbers; there are also `gt`, `le`, `min_length`, `max_length` and `pattern`.
- **Aliases**: `alias="stargazers_count"` reads the API's field name into your own name, `stars`.
- **Nested models**: `owner: Owner` validates the inner object too.
- Keys the model doesn't declare are ignored by default.

## Loading and dumping

| Method | What it does |
|---|---|
| `Repo.model_validate(d)` | Validate a dict (for example from `r.json()`) |
| `Repo.model_validate_json(text)` | Parse and validate a JSON string in one step |
| `repo.model_dump()` | Back to a dict |
| `repo.model_dump_json()` | Back to a JSON string |
| `Repo.model_json_schema()` | A **JSON Schema** describing the model |

The JSON Schema is useful beyond documentation: AI model APIs can use it to return replies in exactly this shape, which is called structured output.

## Reading a ValidationError

```python
try:
    Repo.model_validate({"name": "x", "stargazers_count": "many", "owner": {"login": "a"}})
except ValidationError as err:
    print(err)
```

```text
2 validation errors for Repo
stargazers_count
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='many', input_type=str]
pushed_at
  Field required [type=missing, ...]
```

Pydantic reports **every** problem at once, each with the field name and the bad value, instead of stopping at the first.

## Settings from the environment

The companion package **pydantic-settings** gives you a `BaseSettings` class whose fields are read from environment variables (and optionally a `.env` file), with the same conversion and validation. It is a tidy way to check configuration at start-up.

## Choosing

| Use | When |
|---|---|
| `dataclass` | Internal records your own code creates; no dependency, fast, no validation |
| Pydantic `BaseModel` | Data arriving from outside: API responses, config files, user input, AI replies |

A common pattern: validate with Pydantic at the edge, then work with clean, typed objects everywhere else.

## Try it

1. Run `uv add pydantic` in a project.
2. Paste the `Owner` and `Repo` models into a script, validate the sample dict `{"name": "octo-app", "stargazers_count": "42", "pushed_at": "2026-12-20T10:15:02Z", "owner": {"login": "my-org"}}` and print `repo.stars + 1`.
3. Change `"42"` to `"many"` and remove `pushed_at`; read the two errors.
4. Print `Repo.model_json_schema()`.
5. Clean up: delete the script.

## Common mistakes

- Expecting a dataclass to reject wrong types at run time. It doesn't.
- Using a mutable default such as `tags: list[str] = []` in a dataclass, which raises an error; use `default_factory`.
- Validating the same data again and again deep inside the program instead of once at the edge.
- Catching `ValidationError` and hiding it; show the field names so the cause is obvious.
- Forgetting an alias, then finding the field always holds its default.

## Key terms

- **Model**: a class that describes the fields and types of a record.
- **dataclass**: a standard library decorator that generates a record class from annotated fields.
- **Validation**: checking that data has the right fields, types and values.
- **Alias**: an alternative name used when reading data, such as an API's field name.
- **JSON Schema**: a JSON description of a data shape, generated from a model.
- **ValidationError**: Pydantic's exception listing every problem found.
