# Dictionaries: key-value data, nesting and frozendict

A cloud API returns a description of a virtual machine: its name, its region, its tags, its disks. A config file holds settings by name. A log summary counts errors by service. All three are the same shape: values looked up by a name. In Python that shape is a **dictionary**, and it is the type you will use more than any other when you automate.

## What a dictionary is

A **dictionary** (`dict`) maps **keys** to **values**. Keys are unique and must be hashable (strings, numbers, tuples); values can be anything, including other dictionaries and lists. Dictionaries keep the order in which keys were inserted.

```python
server = {"name": "web-01", "region": "eu-west", "cpu": 4}
server["cpu"]            # 4
server["state"] = "running"   # add or replace a key
```

## Reading safely

- `server["owner"]` raises `KeyError` when the key is missing. Use it when the key **must** be there: a crash with a clear error beats carrying on with bad data.
- `server.get("owner")` returns `None` when the key is missing, and `server.get("owner", "unknown")` returns your default. Use it for optional fields.
- `"owner" in server` tests whether a key exists.

## Changing and walking a dictionary

| Operation | Example |
|---|---|
| Update several keys | `server.update({"cpu": 8, "env": "prod"})` |
| Merge into a new dict | `merged = defaults \| overrides` (right side wins) |
| Remove and return | `server.pop("env", None)` |
| Set only if missing | `server.setdefault("tags", {})` |
| Walk keys and values | `for key, value in server.items():` |
| Just the keys or values | `server.keys()`, `server.values()` |

Merging with `|` is the cleanest way to apply settings in layers: `config = defaults | file_settings | env_settings`, where later layers override earlier ones.

## Counting and grouping

Two helpers from the standard library `collections` module save a lot of code:

```python
from collections import Counter, defaultdict

levels = ["ERROR", "INFO", "ERROR", "WARN", "ERROR"]
counts = Counter(levels)              # Counter({'ERROR': 3, 'INFO': 1, 'WARN': 1})
counts.most_common(1)                 # [('ERROR', 3)]

by_region = defaultdict(list)
for s in [{"name": "web-01", "region": "eu"}, {"name": "db-01", "region": "us"}]:
    by_region[s["region"]].append(s["name"])
# {'eu': ['web-01'], 'us': ['db-01']}
```

A `Counter` counts how many times each value appears. A `defaultdict(list)` creates an empty list the first time a new key is used, so you can append without checking whether the key exists.

A **dict comprehension** builds a dictionary in one line: `{s["name"]: s["cpu"] for s in servers}`.

## Nested data

JSON and YAML documents become nested dictionaries and lists. Reach into them one level at a time:

```python
vm = {"name": "web-01", "tags": {"owner": "team-a"}, "disks": [{"size_gb": 64}, {"size_gb": 128}]}
vm["tags"].get("owner")                          # 'team-a'
sum(d["size_gb"] for d in vm.get("disks", []))   # 192
```

When a level might be missing, use `get` with an empty default at each step (`vm.get("tags", {}).get("owner")`) rather than a chain of square brackets that crashes on the first gap.

## A top-N report

To list the services with the most errors, sort the dictionary's items by value:

```python
errors = {"api": 42, "web": 7, "worker": 19}
for service, n in sorted(errors.items(), key=lambda kv: kv[1], reverse=True)[:2]:
    print(f"{service:<8}{n:>4}")
```

`Counter.most_common(2)` gives the same result when you already have a `Counter`.

## frozendict

Python 3.15 added a built-in **`frozendict`**: a dictionary that can't be changed after it is created. Because it can't change, it is **hashable** (as long as its values are), so it can be a set member or a key in another dictionary, and it is safe to share as a constant.

```python
DEFAULTS = frozendict(region="eu-west", env="dev")
```

A `frozendict` is not a subclass of `dict`, so `isinstance(x, dict)` is `False` for it. When a function should accept both, check against `collections.abc.Mapping` instead.

## Try it

1. In the REPL, create the `server` dictionary above and read a missing key with square brackets and with `get`.
2. Merge `{"env": "dev", "cpu": 2} | {"cpu": 8}` and see which `cpu` wins.
3. Count a list of log levels with `Counter` and print `most_common(2)`.
4. Group a few server records by region with `defaultdict(list)`.
5. On Python 3.15, create a `frozendict` and try to assign a new key to see the error.
6. Leave the REPL; nothing to clean up.

## Common mistakes

- Using square brackets for optional fields and crashing with `KeyError`.
- Using `get` for required fields and carrying on silently with `None`.
- Changing a dictionary's size while looping over it; loop over `list(d.items())` instead.
- Expecting `isinstance(x, dict)` to accept a `frozendict`.

## Key terms

- **Dictionary**: a mapping of unique keys to values, kept in insertion order.
- **`KeyError`**: the error for a missing key read with square brackets.
- **`Counter`**: a dictionary that counts occurrences.
- **`defaultdict`**: a dictionary that creates a default value for new keys.
- **`frozendict`**: an immutable dictionary, hashable when its values are (Python 3.15).
