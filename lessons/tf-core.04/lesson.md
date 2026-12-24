# HCL syntax, files and terraform fmt

Open any Terraform project and you will see the same shapes again and again: a word, a few quoted labels, curly braces, and lines of `name = value`. That is HCL, the HashiCorp Configuration Language. It has very few rules, and once you can name each part of a block you can read any configuration, whatever platform it manages.

## Blocks, labels and arguments

Everything in HCL is built from **blocks** and **arguments**.

```hcl
# A resource block: type "docker_container", local name "web"
resource "docker_container" "web" {
  name  = "demo-web" // an argument: name = value
  image = "nginx:1.29"

  ports { # a nested block
    internal = 80
    external = 8080
  }
}
```

- The **block type** comes first: here `resource`.
- **Labels** follow in quotes. A resource block has two: the resource type (`docker_container`) and a local name you choose (`web`). `data` blocks also have two; `variable`, `output`, `provider` and `module` blocks have one; `terraform` and `locals` blocks have none.
- The **body** sits between curly braces.
- **Arguments** set values: `name = "demo-web"`.
- **Nested blocks** group related settings inside a block, like `ports { ... }`. Some can repeat.
- **Comments** start with `#` or `//` for one line, or sit between `/*` and `*/` for several lines.

Think of HCL as a well-structured form: every box has a label and a value.

## Resource addresses

The resource type and the local name together make the resource's **address**: `docker_container.web`. You use addresses to refer to a resource from elsewhere (`docker_container.web.id`) and on the command line, for example with `terraform state show docker_container.web`. The local name only has to be unique among resources of the same type in the same module.

## The block types

| Block | What it is for |
|---|---|
| `terraform` | Settings for Terraform itself: required version, providers, backend |
| `provider` | Configuration for one provider, such as a region |
| `resource` | An object Terraform creates and manages |
| `data` | An existing object Terraform reads |
| `variable` | An input value |
| `output` | A value the configuration returns |
| `locals` | Named values computed inside the configuration |
| `module` | A call to another module |
| `import`, `moved`, `removed`, `check` | Bringing objects in, renaming, letting go, and health checks |

## Files: one configuration, many names

Terraform loads **every `.tf` file in the directory** as one configuration. It does not care about file names or order; the names are for people. A common layout is:

- `versions.tf` for the `terraform` block;
- `providers.tf` for provider blocks;
- `main.tf` for resources;
- `variables.tf` for inputs;
- `outputs.tf` for outputs.

Subfolders are **not** loaded automatically. A subfolder is a separate module that you call with a `module` block.

Terraform also reads files ending in `.tf.json`: the same configuration written as JSON. This exists for **generated files** made by other tools; people normally write `.tf`.

## terraform fmt

`terraform fmt` rewrites your files into the **canonical style**: two-space indentation, aligned equals signs in a group of arguments, and consistent spacing. It changes layout only, never meaning. Think of it as the clerk who straightens the paperwork.

- `terraform fmt` formats the files in the current directory and lists the files it changed.
- `-recursive` also formats subfolders.
- `-check` changes nothing and returns a **non-zero exit code** if any file needs formatting: ideal for a pipeline.
- `-diff` shows the changes it makes, as a diff.

## Worked example

A teammate pushes this:

```hcl
resource "docker_container" "web" {
name = "demo-web"
  image    = "nginx:1.29"
    restart = "unless-stopped"
}
```

The pipeline runs `terraform fmt -check` and fails. Locally, `terraform fmt -diff` shows the fix:

```diff
-name = "demo-web"
-  image    = "nginx:1.29"
-    restart = "unless-stopped"
+  name    = "demo-web"
+  image   = "nginx:1.29"
+  restart = "unless-stopped"
```

The teammate commits the formatted file, and the check passes.

## Try it

1. In an empty folder, create `main.tf` with the messy block above.
2. Run `terraform fmt -check` and then `echo $?` to see the non-zero exit code.
3. Run `terraform fmt -diff` and read the changes.
4. Run `terraform fmt -check` again: it now prints nothing and returns zero.
5. Move the block into a file called `web.tf`. Add a `versions.tf` with a `terraform` block whose `required_providers` sets `docker = { source = "kreuzwerker/docker", version = "~> 4.7" }`, then run `terraform init` and `terraform validate`: the file name made no difference.
6. Clean up: delete the folder.

## Common mistakes

- Thinking file names matter. Terraform merges every `.tf` file in the folder; `main.tf` is only a convention.
- Expecting subfolders to load automatically. They are separate modules.
- Mixing up the two labels of a resource block: the first is the resource type from the provider, the second is your local name.
- Believing `terraform fmt -check` fixes files. It only reports; plain `terraform fmt` makes the changes.
- Expecting `terraform fmt` to catch errors. It formats; `terraform validate` checks.

## Key terms

- **HCL**: HashiCorp Configuration Language, the language of `.tf` files.
- **Block**: a block type, optional labels and a body in curly braces.
- **Argument**: a `name = value` line that sets a value.
- **Nested block**: a block inside another block's body.
- **Resource address**: type and local name, such as `docker_container.web`.
- **terraform fmt**: rewrites files to the canonical style; `-check`, `-diff` and `-recursive` control it.
