# Dynamic blocks

Some resource arguments are not single values but **nested blocks** that can repeat. A Docker container has one `ports` block per published port. A firewall rule set has one `ingress` block per rule. A settings resource may have one `setting` block per option. `count` and `for_each` repeat whole resources, not the blocks inside them. When the number of nested blocks depends on input, you need a **dynamic block**.

## The problem

Written out by hand, two published ports look like this:

```hcl
ports {
  internal = 80
  external = 8093
}

ports {
  internal = 443
  external = 8443
}
```

That is fine when the ports never change. But if each environment publishes a different set of ports, or a module lets callers choose, you can't know in advance how many blocks to write.

## The syntax

```hcl
variable "ports" {
  type = list(object({
    internal = number
    external = number
  }))
  default = [
    { internal = 80, external = 8093 },
    { internal = 443, external = 8443 },
  ]
}

resource "docker_container" "web" {
  name  = "demo-web"
  image = docker_image.nginx.image_id

  dynamic "ports" {
    for_each = var.ports
    content {
      internal = ports.value.internal
      external = ports.value.external
    }
  }
}
```

- `dynamic "ports"` names the nested block type to generate.
- `for_each` takes a list, set or map, and Terraform produces one `ports` block per element.
- `content { }` is the body of each generated block.
- Inside `content`, the **iterator** is named after the block: `ports.key` is the index or map key, and `ports.value` is the element.

The plan shows exactly what you would have written by hand:

```text
+ ports {
    + external = 8093
    + internal = 80
    + ip       = "0.0.0.0"
    + protocol = "tcp"
  }
+ ports {
    + external = 8443
    + internal = 443
    + ip       = "0.0.0.0"
    + protocol = "tcp"
  }
```

Think of it as a mail merge: one letter template, the `content` block, and one letter per row of the spreadsheet, the `for_each` collection.

The variable that drives it is an ordinary typed list of objects. Giving it a precise type, rather than `any`, means a caller who passes a port as text or forgets the `external` field gets a clear error before anything is generated. Typed input and a dynamic block work well together: the type describes what each block needs, and the dynamic block turns each element into one.

## Renaming the iterator

If the block name is long, or you nest dynamic blocks and need to tell the iterators apart, set `iterator`:

```hcl
dynamic "ports" {
  for_each = var.ports
  iterator = p
  content {
    internal = p.value.internal
    external = p.value.external
  }
}
```

## Nesting

A `content` block can contain another dynamic block, for example rules that each have several sub-entries. It works, but two levels of iterators quickly become hard to read and review. If you find yourself nesting, consider reshaping the input variable so one level is enough, or moving the logic into a local value with a clear name.

## Limits

A dynamic block can generate only nested blocks that belong to the resource's own schema. It **cannot** generate meta-argument blocks such as `lifecycle` or `provisioner`. Trying it fails during validation:

```text
Error: Unsupported block type

Blocks of type "lifecycle" are not expected here.
```

Dynamic blocks also can't create arguments: only blocks. For a plain attribute that may or may not be set, use a conditional value or `null`.

## When not to use them

Dynamic blocks hide the shape of a resource behind a loop. A reader has to look at the variable to know how many blocks there are and what they contain. So:

- use a dynamic block when the blocks really come from **input**: a variable, a module argument, a map per environment;
- write the blocks out when they are **fixed**. Two static `ports` blocks are easier to read than a loop over a hard-coded list.

A useful test: if you would never change the list without also changing the code around it, the list isn't really input, and the blocks should be written out. Inside a reusable module, where callers decide, a dynamic block is usually the right choice; in a small root configuration with a fixed shape, it usually isn't.

Overusing dynamic blocks makes a module harder to understand, which is the opposite of what a module is for.

## Worked example

A module for a web container accepts a `ports` variable. The default publishes only port 80. A caller for a test environment passes two ports, and a caller for an internal service passes an empty list, which simply produces no `ports` blocks at all. One module serves all three cases, and each plan shows the exact blocks generated.

## Try it

You need Terraform and Docker.

1. Save the `ports` variable and the container above, plus a `docker_image` for `nginx:latest` and a `terraform` block requiring `kreuzwerker/docker` `~> 4.7`. Run `terraform init`.
2. Run `terraform plan` and find the two `ports` blocks.
3. Add `iterator = p` and change `ports.value` to `p.value`. Run `terraform validate`.
4. Run `terraform plan -var 'ports=[]'` and confirm no ports are published.
5. Clean up: there is nothing to destroy unless you applied; if you did, run `terraform destroy`.

## Common mistakes

- Using `count` or `for_each` on the resource when only a nested block should repeat.
- Referring to `each.value` inside `content`. The iterator is the block name (or `iterator`), not `each`.
- Trying to generate a `lifecycle` block dynamically. Meta-argument blocks can't be dynamic.
- Wrapping fixed, hard-coded blocks in a dynamic block just to make them shorter.
- Nesting dynamic blocks two or three levels deep instead of simplifying the input.

## Key terms

- **Nested block**: a block inside a resource, such as `ports`, that can repeat.
- **Dynamic block**: generates one nested block per element of a collection.
- **content**: the body of each generated block.
- **Iterator**: the temporary name for the current element, `BLOCK.key` and `BLOCK.value`.
