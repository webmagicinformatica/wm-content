# Expressions: conditionals, for expressions and splats

Production needs three replicas and dev needs one. A list of service names has to become a map of ports. Every server's name has to be collected into one list for an output. You could write each of these out by hand, but then every change means editing in several places. Terraform's **expressions** let you shape data once, from the values you already have.

## Why expressions matter

Most values in a configuration are not typed in by hand. They are **derived**: a name built from an environment, a count chosen by a condition, a map built from a list. Writing them as expressions means there is one source of truth. Change the input, and every derived value follows on the next plan, with no risk of one copy being forgotten.

Expressions are also where configurations become hard to read, so the goal is not to be clever. Aim for expressions a teammate can understand in one reading, and move anything longer into a named local.

## Operators

- **Arithmetic**: `+`, `-`, `*`, `/`, `%` (remainder). `(5 + 3) * 2` is `16`; `10 % 3` is `1`.
- **Comparison**: `==`, `!=`, `<`, `<=`, `>`, `>=`.
- **Logical**: `&&` (and), `||` (or), and a leading `!` (not). `5 >= 3 || false` is `true`.

## Conditional expressions

```hcl
replicas = var.env == "prod" ? 3 : 1
```

The form is `condition ? true_value : false_value`. If the condition is true, the result is the first value; otherwise, the second. Both results must have **compatible types**: `true ? ["a"] : { a = 1 }` fails with "Inconsistent conditional result types". A common use is turning something on or off: `count = var.enabled ? 1 : 0`.

## for expressions

A `for` expression builds a new collection from an existing one. Square brackets make a **list**; curly braces make a **map**:

```hcl
[for s in var.names : upper(s)]
{ for k, v in var.services : k => v.port }
```

With `names = ["web", "api", "docs"]`, the first gives `["WEB", "API", "DOCS"]`. With a map of service objects, the second gives `{ "api" = 8081, "web" = 8080 }`: each key mapped to its port.

An `if` clause at the end **filters**:

```hcl
[for s in var.names : s if s != "api"]
```

gives `["web", "docs"]`. Over a list you can also ask for the index: `[for i, s in var.names : "${i}-${s}"]` gives `["0-web", "1-api", "2-docs"]`.

Think of a `for` expression as a sorting machine on a conveyor belt: items go in, each is transformed or dropped, and a new collection comes out.

Two details often surprise people. First, a map `for` expression produces keys in **lexical order**, whatever order the input had. Second, if two elements produce the same key, Terraform reports an error, because map keys must be unique; adding `...` after the value (`k => v...`) groups duplicates into lists instead.

## Splat expressions

A **splat** is shorthand for the most common `for` expression, collecting one attribute from every element of a list:

```hcl
var.servers[*].name
```

is the same as `[for s in var.servers : s.name]`. With two servers named `web` and `api`, both give `["web", "api"]`. Splats work on lists, and on resources created with `count`.

## String templates

Inside a quoted string, `${ ... }` inserts a value: `"env-${var.env}"` gives `"env-dev"`. Templates can also contain **directives**:

- `%{if condition}...%{else}...%{endif}` chooses text.
- `%{for x in list}...%{endfor}` repeats text.

For longer text, use a **heredoc** string. `<<-EOT` strips the common indentation:

```hcl
locals {
  banner = <<-EOT
    Environment: ${var.env}
    %{if var.env == "prod"}Handle with care.%{else}Safe to experiment.%{endif}
  EOT
}
```

With `env = "dev"`, `local.banner` is two lines: `Environment: dev` and `Safe to experiment.`

## Practise in terraform console

`terraform console` evaluates expressions against your configuration's variables, locals and state. Try an expression there before putting it into a file; it is much faster than a plan. Pipe one expression at a time for a quick answer:

```bash
echo '[for s in var.names : upper(s)]' | terraform console
```

## Which one to use

| You want | Use |
|---|---|
| One of two values | A conditional expression |
| A transformed or filtered list | `[for ... : ...]`, with `if` to filter |
| A map built from a list or another map | `{for ... : key => value}` |
| One attribute from every element of a list | A splat, `list[*].attr` |
| Text with values, choices or repetition | A string template, or a heredoc for several lines |

## Worked example

A configuration has `var.servers`, a list of objects with `name` and `port`. Three outputs shape the same data three ways:

```hcl
output "names" {
  value = var.servers[*].name
}

output "ports_by_name" {
  value = { for s in var.servers : s.name => s.port }
}

output "high_ports" {
  value = { for s in var.servers : s.name => s.port if s.port > 8080 }
}
```

With `web` on 8080 and `api` on 8081, they give `["web", "api"]`, `{ api = 8081, web = 8080 }` and `{ api = 8081 }`. One input, three views, no copying.

## Try it

1. Declare `variable "names"` (a list of strings, `default = ["web", "api", "docs"]`) and `variable "env"` (default `"dev"`) in an empty folder and run `terraform init`.
2. In `terraform console`, try `var.env == "prod" ? 3 : 1`.
3. Try `[for s in var.names : upper(s)]` and then add `if s != "api"`.
4. Try `"%{for n in var.names}${n} %{endfor}"`.
5. Try `true ? ["a"] : { a = 1 }` and read the error. Type `exit`. Clean up: delete the folder.

## Common mistakes

- Mixing types in a conditional's two results.
- Using square brackets when you want a map, or curly braces when you want a list.
- Forgetting the `=>` between key and value in a map `for` expression.
- Expecting a map `for` expression to keep your order. Maps are ordered by key.
- Writing long, nested expressions inline. Give them a name with a local and test them in the console first.

## Key terms

- **Conditional expression**: `condition ? a : b`.
- **for expression**: builds a list (`[for ...]`) or a map (`{for ... => ...}`) from a collection, with an optional `if` filter.
- **Splat expression**: `list[*].attribute`, shorthand for a simple `for` expression.
- **Template directive**: `%{if}` or `%{for}` inside a string.
- **Heredoc**: a multi-line string between `<<-EOT` and `EOT`.
