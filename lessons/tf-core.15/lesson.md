# Complex types: lists, maps, sets, objects and tuples

A web stack has three services. Each needs an image, a port and, sometimes, a number of replicas. You could declare nine separate variables, or one variable that holds all three services in a structured way. Terraform's **type system** makes the second option safe: it checks every value against the shape you declare, and tells you exactly what is wrong when it does not fit.

## Primitive types

- `string`: text, such as `"nginx:latest"`.
- `number`: whole or decimal numbers, such as `8080`.
- `bool`: `true` or `false`.

Two special words are also worth knowing. `any` in a type means "work out the type from the value". `null` means "no value": an argument set to `null` behaves as if it were left out.

## Collection types: every element the same type

| Type | What it is | Example value | Access |
|---|---|---|---|
| `list(string)` | Ordered sequence | `["web", "api", "docs"]` | `var.names[0]` is `"web"` |
| `map(number)` | Keys (always strings) to values | `{ web = 8080, api = 8081 }` | `var.ports["web"]` or `var.ports.web` |
| `set(string)` | Unordered, unique values | `toset(["a", "b", "a"])` gives `"a"`, `"b"` | No index; loop over it |

Lists start counting at **0**, and an index past the end is an "Invalid index" error. Sets have **no index at all**: `toset(["b", "a"])[0]` fails, because elements of a set are identified only by their value. Sets are what `for_each` often loops over.

## Structural types: named or positioned parts of different types

- `object({ name = string, port = number })`: named attributes, each with its own type. Access with `var.server.port`.
- `tuple([string, number])`: a fixed number of positions, each with its own type, such as `["web", 8080]`. Access with `var.pair[1]`.

The difference to remember: **collections** hold any number of elements of **one** type; **structural** types have a **fixed** shape whose parts can differ.

Think of a list as a numbered queue, a map as a labelled pigeonhole rack, a set as a bag of unique marbles, and an object as a filled-in form.

## Optional object attributes

Callers should not have to set every attribute. Mark an attribute optional, with a default:

```hcl
variable "services" {
  type = map(object({
    image    = string
    port     = number
    replicas = optional(number, 1)
  }))
  default = {
    web = { image = "nginx:latest", port = 8080, replicas = 2 }
    api = { image = "nginx:latest", port = 8081 }
  }
}
```

The `api` service does not set `replicas`, so Terraform fills in `1`. Without a default, `optional(number)` fills in `null`.

## Reading values

In `terraform console`, with the variable above:

| Expression | Result |
|---|---|
| `var.services["api"].replicas` | `1` |
| `var.services.web.port` | `8080` |
| `lookup({ a = 1 }, "b", 0)` | `0` |
| `var.services["docs"]` | Error: Invalid index |
| `lookup(var.services, "docs", null)` | `null` |

`lookup(map, key, default)` returns the default instead of failing when a key is missing.

## Choosing a type

Start from how the value will be used:

- A fixed number of named settings, such as one server's name and port: an `object`.
- Any number of similar things, looked up by name: a `map(object(...))`. The keys make good, stable names for `for_each` later.
- Any number of similar things where order matters: a `list(...)`.
- Unique names with no order, such as a list of allowed users: a `set(string)`.

Be as precise as you can. A precise type documents the input, validates it and forms a contract with every caller; `any` gives up all three.

## Type conversion

Terraform converts values automatically where it is safe: the string `"8080"` becomes the number `8080` for a `number` variable, and a tuple literal becomes a list. You can also convert explicitly:

- `tolist`, `toset` and `tomap` convert to a collection type. `toset` removes duplicates and sorts strings.
- `convert(value, type)` (since Terraform 1.15) converts to any type you describe, for example `convert({ name = "web", port = "8080" }, object({ name = string, port = number }))` gives a port of `8080` as a number.

## Worked example

A team describes its stack in one variable of type `map(object({ image = string, port = number, replicas = optional(number, 1) }))`. A caller passes three services and sets `replicas` only for `web`. Terraform checks the whole value at the start of the run: a service with no `port` fails before anything changes with `"web": attribute "port" is required`, and `port = "eighty"` fails with "a number is required". Inside the configuration, `var.services["web"].port` and `var.services.api.replicas` read individual values, and later a `for_each` over the map creates one container per service.

## Try it

1. Save the `services` variable above in `variables.tf` and run `terraform init`.
2. In `terraform console`, try `var.services.web`, `var.services["api"].replicas` and `type(var.services)`.
3. Try `toset(["b", "a", "b"])` and then `toset(["b", "a"])[0]`. Read the error.
4. Try `lookup(var.services, "docs", null)`.
5. Type `exit` to leave the console. Clean up: delete the folder.

## Common mistakes

- Indexing a set. Sets have no order and no index; convert with `tolist` or loop over them.
- Confusing `map(object(...))` with `object(...)`: a map can have any number of keys, an object has exactly its declared attributes.
- Expecting `var.names[3]` to return `null` for a short list. It is an error; use `try` or `lookup` patterns for optional values.
- Forgetting that map keys are always strings.
- Using `any` everywhere and losing the checks a precise type gives you.

## Key terms

- **Collection type**: `list`, `map` or `set`; all elements share one type.
- **Structural type**: `object` or `tuple`; a fixed shape whose parts can have different types.
- **optional()**: marks an object attribute as optional, with an optional default.
- **lookup()**: reads a map key, with a default if it is missing.
- **convert()**: explicit conversion to any type, since Terraform 1.15.
- **null**: no value; an argument set to `null` is treated as unset.
