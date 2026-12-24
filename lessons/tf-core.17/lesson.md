# Built-in functions and terraform console

You need a subnet range carved out of a larger network, a JSON policy document built from a map, and a web page rendered from a template with a list of links. In a general-purpose language you might write helper functions. In Terraform you don't write functions: you pick the right **built-in function**, and you test it in **terraform console** before using it.

## Only built-in functions

Terraform's language has a fixed library of built-in functions, called as `name(arguments)`, such as `upper("web")`. You cannot define your own functions in HCL. Providers can add **provider-defined functions**, which you call with a namespace: `provider::NAME::FUNCTION(...)`, where `NAME` is the provider's local name; check the provider's documentation for what it offers.

Think of functions as kitchen gadgets: you don't invent new ones, you learn which one does the job.

## Strings

| Function | Example | Result |
|---|---|---|
| `format` | `format("%s-%03d", "web", 7)` | `"web-007"` |
| `join` | `join(", ", ["a", "b"])` | `"a, b"` |
| `split` | `split(",", "a,b,c")` | `["a", "b", "c"]` |
| `lower`, `upper` | `upper("web")` | `"WEB"` |
| `replace` | `replace("hello world", "world", "you")` | `"hello you"` |
| `trimspace` | `trimspace("  hi  ")` | `"hi"` |
| `substr` | `substr("terraform", 0, 5)` | `"terra"` |

## Collections

| Function | Example | Result |
|---|---|---|
| `length` | `length(["web", "api", "docs"])` | `3` |
| `merge` | `merge({ env = "dev" }, { team = "web" })` | `{ env = "dev", team = "web" }` |
| `concat` | `concat(["a"], ["b", "c"])` | `["a", "b", "c"]` |
| `flatten` | `flatten([["a"], ["b", ["c"]]])` | `["a", "b", "c"]` |
| `keys`, `values` | `keys({ b = 2, a = 1 })` | `["a", "b"]` |
| `lookup` | `lookup({ a = 1 }, "b", 0)` | `0` |
| `contains` | `contains(["a", "b"], "b")` | `true` |
| `distinct` | `distinct(["a", "a", "b"])` | `["a", "b"]` |
| `zipmap` | `zipmap(["web", "api"], [8080, 8081])` | `{ api = 8081, web = 8080 }` |
| `coalesce` | `coalesce("", "fallback")` | `"fallback"` |

`merge` is the usual way to combine common labels with resource-specific ones: later maps win when keys repeat. `coalesce` is handy for defaults: it skips empty strings and nulls and returns the first real value. `flatten` is often used to turn nested lists, such as a list of services each with a list of ports, into one flat list that a loop can use.

Functions can be nested, and the result of one becomes an argument of the next: `upper(join("-", ["shop", var.env]))` gives `"SHOP-DEV"` in dev. Keep nesting shallow; two levels are easy to read, four are not. When an expression grows, give it a name with a local.

## Encoding and files

- `jsonencode` and `yamlencode` turn a Terraform value into JSON or YAML text: `jsonencode({ name = "web", port = 8080 })` gives `{"name":"web","port":8080}`. This is far safer than building JSON by hand in a string.
- `base64encode` encodes text: `base64encode("hello")` is `"aGVsbG8="`.
- `file("path")` reads a file as a string; `fileexists("path")` checks first.
- `templatefile("path", { ... })` renders a template file with variables, including `%{for}` and `%{if}` directives.

```text
<h1>${title}</h1>
<ul>
%{ for p in pages ~}
  <li>${p}</li>
%{ endfor ~}
</ul>
```

`templatefile("index.tftpl", { title = "Docs", pages = ["home", "faq"] })` renders a heading and two list items. The `~` trims the newline next to a directive, so no blank lines appear.

## Networking and other functions

- `cidrsubnet("10.0.0.0/16", 8, 2)` adds 8 bits to the prefix and picks subnet number 2: `"10.0.2.0/24"`.
- `cidrhost("10.0.2.0/24", 5)` gives host number 5 in that range: `"10.0.2.5"`.
- `timestamp()` and `uuid()` return a **new value on every run**. Used in a resource argument, they make every plan show a change, so use them with care.
- `try(expr, fallback)` returns the first expression that works: `try(var.services["docs"].port, 80)` gives `80` when there is no `docs` entry.
- `can(expr)` returns `true` or `false`, which suits validation conditions.

## terraform console

`terraform console` opens an interactive prompt in the working directory. It evaluates expressions against the configuration's **variables, locals and the current state**, so `var.env` or `docker_container.web.name` work exactly as they would in a file. Leave with `exit` or **Ctrl-D**.

For a single answer, pipe the expression in:

```bash
echo 'cidrsubnet("10.0.0.0/16", 8, 2)' | terraform console
```

This is the fastest way to check a function's arguments, its result and its type before you commit to it.

## Worked example

A web container should serve a generated index page listing the site's pages. The configuration keeps the page names in a list variable, renders `index.tftpl` with `templatefile`, and passes the result to the file the container serves. Before wiring it up, you check `templatefile(...)` in the console, see the exact HTML, and fix a stray blank line by adding `~` to the directives. The plan then shows exactly that content.

## Try it

1. In an empty folder, create `main.tf` with one `variable "names"` (default `["web", "api", "docs"]`) and run `terraform init`.
2. Start `terraform console` and try `length(var.names)`, `join(", ", var.names)` and `zipmap(var.names, [8080, 8081, 8082])`.
3. Try `cidrsubnet("10.0.0.0/16", 8, 2)` and `cidrhost("10.0.2.0/24", 5)`.
4. Create `index.tftpl` as above and try `templatefile("index.tftpl", { title = "Docs", pages = var.names })`.
5. Leave with `exit`. Clean up: delete the folder.

## Common mistakes

- Looking for a way to define your own function in HCL. There is none; combine built-ins, or use a provider-defined function.
- Using `timestamp()` or `uuid()` in a resource argument and getting a change on every plan.
- Building JSON with string interpolation instead of `jsonencode`.
- Forgetting that `merge` lets later maps win on duplicate keys.
- Forgetting that the console reads the current state: before an apply, a new resource's attributes show as `(known after apply)`.

## Key terms

- **Built-in function**: one of Terraform's fixed library of functions.
- **Provider-defined function**: a function supplied by a provider, called as `provider::NAME::FUNCTION`.
- **templatefile**: renders a template file with variables.
- **cidrsubnet**: calculates a subnet range from a larger one.
- **try / can**: safe access to values that may not exist.
- **terraform console**: an interactive prompt that evaluates expressions against your configuration and state.
