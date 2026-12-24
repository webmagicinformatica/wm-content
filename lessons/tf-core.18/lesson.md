# count and for_each: many resources from one block

You need three storage volumes for three services: web, api and docs. Copying the resource block three times works until there are ten services, or until someone edits one copy and forgets the others. Terraform has two meta-arguments that create **many instances from one block**: `count` and `for_each`. They look similar, but they behave very differently when the list changes.

## count: instances by number

```hcl
variable "names" {
  type    = list(string)
  default = ["web", "api", "docs"]
}

resource "docker_volume" "by_index" {
  count = length(var.names)
  name  = "demo-c-${var.names[count.index]}"
}
```

`count = N` creates N instances, addressed by **index**: `docker_volume.by_index[0]`, `[1]`, `[2]`. Inside the block, `count.index` is the current number, starting at 0.

A common pattern makes a resource optional:

```hcl
count = var.enabled ? 1 : 0
```

## for_each: instances by key

```hcl
resource "docker_volume" "by_key" {
  for_each = toset(var.names)
  name     = "demo-f-${each.key}"
}
```

`for_each` takes a **map** or a **set of strings** and creates one instance per element, addressed by **key**: `docker_volume.by_key["web"]`, `["api"]`, `["docs"]`. Inside the block:

- `each.key` is the map key or the set element;
- `each.value` is the map value (for a set, the same as the key).

A list must be converted with `toset()` first, because `for_each` needs unique keys.

## Why for_each is usually better

Remove `api` from the middle of the list and compare the plans:

```text
# docker_volume.by_index[1] must be replaced
    ~ name = "demo-c-api" -> "demo-c-docs" # forces replacement
# docker_volume.by_index[2] will be destroyed
# (because index [2] is out of range for count)
# docker_volume.by_key["api"] will be destroyed
# (because key ["api"] is not in for_each map)
Plan: 1 to add, 0 to change, 3 to destroy.
```

With `count`, the indexes **shift**: `docs` moves from index 2 to index 1, so instance `[1]` is replaced with docs' settings and instance `[2]` is destroyed. Two volumes are touched to remove one. With `for_each`, only `["api"]` is destroyed; the other keys are untouched. For volumes or databases, that difference is the difference between losing data and not.

Think of `count` as numbered cinema seats and `for_each` as reserved seats with names on them: when one person leaves, nobody else has to move.

Use `count` for identical copies or an on/off switch; use `for_each` whenever instances have identities of their own.

## for_each keys must be known at plan time

Terraform must know every key **during plan**, to give every instance an address. Keys derived from attributes that exist only after apply fail:

```text
Error: Invalid for_each argument

The "for_each" set includes values derived from resource attributes that
cannot be determined until apply...
```

Build keys from **variables**, locals or other known values, not from IDs or generated names. Values (`each.value`) may be unknown; only the keys must be known.

## Referring to many instances

- One instance: `docker_volume.by_index[0].name` or `docker_volume.by_key["web"].name`.
- All instances of a `count` resource: a splat, `docker_volume.by_index[*].name`.
- All instances of a `for_each` resource, which is a map: `values(docker_volume.by_key)[*].name`, or a `for` expression such as `{ for k, v in docker_volume.by_key : k => v.name }`.

## Maps carry settings

A set of names is enough when every instance is the same apart from its name. When instances differ, use a map: the key is the identity and the value carries the settings. For example, a map of services to their sizes, or a map of names to objects with an image and a port. Inside the block, `each.value.port` reads one field of the current object. Adding a new service is then one new entry in a variable, and the plan shows exactly one new instance with its key.

If you are already using `count` and want to switch, a `moved` block can tell Terraform that `[0]` is now `["web"]`, so the change is a rename in state rather than a destroy and create. That is covered with the other state tools.

## On modules too

`count` and `for_each` also work on `module` blocks, so one module call can create a copy of a whole set of resources per environment or per service.

## Worked example

A team runs one volume per service from a map: `for_each = var.services`, `name = "data-${each.key}"`. When the `api` service is retired, the plan destroys exactly one volume, `["api"]`. An output `{ for k, v in docker_volume.data : k => v.name }` lists the remaining volumes by service name, and nothing else moves.

## Try it

You need Terraform and Docker.

1. Save both resources above, with the `names` variable, and a `terraform` block requiring `kreuzwerker/docker` `~> 4.7`. Run `terraform init` and `terraform apply`.
2. Run `terraform state list` and compare the six addresses.
3. Run `terraform plan -var 'names=["web","docs"]'`. Count what happens to each resource.
4. Try `count = var.enabled ? 1 : 0` on a new resource with a `bool` variable, and plan with `true` and `false`.
5. Clean up: run `terraform destroy`.

## Common mistakes

- Using `count` over a list of names, then removing one from the middle and replacing everything after it.
- Passing a plain list to `for_each`. It needs a map or a set: use `toset()`.
- Building `for_each` keys from values known only after apply.
- Using `count` and `for_each` in the same block. A resource can have only one of them.
- Writing `each.value` for a set and expecting something other than the key.

A good habit is to read the plan line by line whenever a list changes. If you see more replacements than the number of items you removed or added, an index shift is the likely cause.

## Key terms

- **count**: creates N instances addressed by index; `count.index` inside.
- **for_each**: creates one instance per map key or set element; `each.key` and `each.value` inside.
- **Instance address**: `TYPE.NAME[0]` or `TYPE.NAME["key"]`.
- **Index shift**: with `count`, removing an element renumbers the ones after it.
- **toset()**: converts a list to a set so `for_each` can use it.
