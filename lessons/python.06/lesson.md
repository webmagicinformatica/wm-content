# Lists, tuples and sets

Your inventory lists every server you own. Your monitoring tool lists every server it watches. Which servers are in the inventory but not monitored? Which monitored servers no longer exist? With the right collection type, each of those questions is one line of Python.

## Lists: ordered and changeable

A **list** holds items in order, and you can change it: add, remove, reorder.

```python
servers = ["web-01", "web-02"]
servers.append("db-01")          # add one item at the end
servers.extend(["cache-01"])      # add several
servers.insert(0, "lb-01")        # add at a position
last = servers.pop()              # remove and return the last item
servers.remove("web-02")          # remove the first matching value
```

Lists support indexing and slicing exactly like strings, `len(servers)` gives the count and `"db-01" in servers` tests membership.

### Sorting

- `servers.sort()` sorts the list **in place** and returns `None`.
- `sorted(servers)` returns a **new** sorted list and leaves the original alone.
- Both take `key=`, a function that picks what to sort by, and `reverse=True`.

```python
records = [{"name": "web-01", "mem": 16}, {"name": "db-01", "mem": 64}, {"name": "web-02", "mem": 8}]
top_two = sorted(records, key=lambda r: r["mem"], reverse=True)[:2]
# db-01 (64), then web-01 (16)
```

`min()`, `max()` and `sum()` work on lists of numbers, and `min` and `max` take `key=` too.

## Tuples: fixed records

A **tuple** is an ordered collection you cannot change after creating it, written with round brackets: `("web-01", 443)`. Use tuples for small fixed records such as a host and port, or a row returned by a function. **Unpacking** gives the parts names:

```python
host, port = ("web-01", 443)
```

Because tuples can't change, they can be dictionary keys and set members; lists can't.

## Sets: unique values and fast lookups

A **set** holds each value at most once, in no particular order, and answers "is this in the set?" very quickly even for millions of items.

```python
inventory = {"web-01", "web-02", "db-01"}
monitored = {"web-01", "db-01", "old-01"}

inventory - monitored   # {'web-02'}  in the inventory, not monitored
monitored - inventory   # {'old-01'}  monitored, but no longer exists
inventory & monitored   # both
inventory | monitored   # either
```

`set(a_list)` removes duplicates from a list. Write an empty set as `set()`; `{}` is an empty dictionary.

## Two names, one list

Assignment never copies. After `b = a`, both names point at the same list, so `b.append(3)` also changes `a`. Make a real copy with `list(a)`, `a.copy()` or `a[:]`. This isn't a bug: it is what makes passing big lists around cheap, because nothing is copied unless you ask. The same applies to functions: a function that changes a list it was given changes the caller's list.

Never use a list as a default argument value (`def f(items=[])`): the same list is shared between every call. Use `None` and create the list inside.

## List comprehensions

A **list comprehension** builds a new list from an iterable in one readable line:

```python
names = [" web-01 ", "", "db-01"]
clean = [n.strip() for n in names if n.strip()]   # ['web-01', 'db-01']
```

Read it as "the stripped name, for each name, if the stripped name is not empty". Keep comprehensions short; if one needs two conditions and a nested loop, a plain `for` loop is clearer.

## Why sets are fast

Checking `"db-01" in servers` on a list means Python compares the value with every item until it finds a match, so the time grows with the length of the list. A set stores its values by their **hash**, a number computed from the value, and jumps straight to the right place. For ten items the difference is invisible; for a hundred thousand hostnames checked inside a loop, it is the difference between a script that finishes instantly and one that seems to hang. Only **hashable** values can go into a set: numbers, strings, tuples of those, and `frozenset`. Lists and dictionaries can change, so they are not hashable.

## Lists of records

Operations data often arrives as a list of records, where each record is a dictionary or a tuple. The patterns in this lesson combine naturally: loop over the list, keep the records you want with a comprehension, sort them with `key=`, and collect unique values, such as every region in use, with a set: `{r["region"] for r in records}` is a **set comprehension** that does exactly that.

## Choosing the right one

| You need | Use |
|---|---|
| An ordered collection you add to and reorder | list |
| A small fixed record, or a dictionary key made of several parts | tuple |
| Unique values, fast membership tests, differences between groups | set |

## Try it

1. In the REPL, create the `inventory` and `monitored` sets above and print the four set operations.
2. Create the `records` list and print the names of the top two by memory.
3. Run `a = [1, 2]`, `b = a`, `b.append(3)`, then print `a`. Repeat with `b = a.copy()`.
4. Write a comprehension that returns only the names starting with `web`.
5. Leave the REPL; nothing to clean up.

## Common mistakes

- Writing `servers = servers.sort()`, which sets `servers` to `None`. Use `servers.sort()` or `servers = sorted(servers)`.
- Expecting a set to keep its order.
- Using `{}` for an empty set.
- Changing a list through a second name without realising it is the same list.
- Using a mutable default argument.

## Key terms

- **List**: an ordered, mutable sequence.
- **Tuple**: an ordered, immutable sequence.
- **Set**: an unordered collection of unique, hashable values.
- **Unpacking**: assigning the items of a sequence to several names at once.
- **List comprehension**: an expression that builds a list from an iterable.
