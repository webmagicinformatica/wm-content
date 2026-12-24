# Reading a plan: create, update in place, replace and destroy

You change one number in a configuration, a port, and run `terraform plan`. Among fifty lines of output, one says `# forces replacement`, and the summary says `1 to destroy`. If that object were a database, a quick "yes" would delete its data. Reading a plan carefully is the most important habit in Terraform, and it takes only a few symbols to learn.

## The action symbols

Every resource in a plan has a symbol in front of it. The legend at the top of the plan lists the ones that appear.

| Symbol | Meaning |
|---|---|
| `+` | **create** a new object |
| `~` | **update in-place**: change the existing object |
| `-/+` | **destroy and then create replacement** |
| `+/-` | **create replacement and then destroy** (when `create_before_destroy` is set) |
| `-` | **destroy** |
| `<=` | **read** a data source during apply |

Each resource also gets a comment line, such as `# docker_container.web must be replaced`, and inside the block the changed attributes show the same symbols: `~ external = 8090 -> 8091` means the value changes from 8090 to 8091.

Think of a plan as a contractor's itemised quote: new walls, repainted doors, and one wall that has to be knocked down and rebuilt.

## forces replacement

Some arguments cannot be changed on a live object: the platform's API simply has no way to do it. When you change one of those, the provider tells Terraform the object must be replaced, and the plan marks the argument with `# forces replacement`. That comment tells you **why** a `-/+` is happening, which is exactly what you need to decide whether it is acceptable.

## (known after apply)

Some values do not exist until the object is created: an ID, an address, a generated name. Terraform shows them as `(known after apply)`. That is normal for new objects. On an existing object, a value changing to `(known after apply)` usually means the object is being replaced.

## The summary line

The plan ends with a line like:

```text
Plan: 1 to add, 1 to change, 1 to destroy.
```

Read it every time. A replacement counts as one add and one destroy. If you expected only an update and see a destroy, stop and find out why.

## Saved plans

A plain `terraform apply` makes a fresh plan, which might differ from the one you read a minute ago. To apply **exactly** the plan you reviewed, save it:

```bash
terraform plan -out=tfplan
terraform show tfplan            # read it again later
terraform show -json tfplan      # machine-readable, for tools
terraform apply tfplan           # applies exactly this plan, no question
```

A saved plan file can contain sensitive values, so treat it like a secret and don't commit it.

## Refresh

By default, plan first **refreshes**: it reads the real objects so it can spot changes made outside Terraform.

- `-refresh=false` skips that step: faster, but blind to outside changes.
- `-refresh-only` plans only to update state to match reality, without proposing changes to infrastructure.

## Review habits

- Look for every `-` and `-/+`, and find the `forces replacement` reason.
- Be most careful with **stateful** objects: databases, volumes, storage buckets. Replacing them can lose data.
- Compare the summary line with what you expected from your change.
- In a pipeline, review the saved plan, then apply that file.

## Worked example

A container publishes port 8090. You change it to 8091 and also set `keep_locally = true` on its image. The plan shows:

```text
  # docker_container.web must be replaced
-/+ resource "docker_container" "web" {
      ~ id       = "f7ea59395330..." -> (known after apply)
      ~ ports {
          ~ external = 8090 -> 8091 # forces replacement
        }
    }

  # docker_image.nginx will be updated in-place
  ~ resource "docker_image" "nginx" {
      + keep_locally = true
    }

Plan: 1 to add, 1 to change, 1 to destroy.
```

The image is updated in place. The container is replaced because a published port cannot be changed on a running container. For a stateless web server that is fine; for a database it would deserve a second look.

## Try it

You need Terraform and Docker, and a configuration that runs an `nginx` container with a published port.

1. Apply the configuration.
2. Change the published port and run `terraform plan`. Find `forces replacement` and the summary line.
3. Run `terraform plan -out=tfplan`, then `terraform show tfplan`.
4. Run `terraform apply tfplan` and notice that it does not ask for confirmation.
5. Run `terraform plan -refresh-only` and read the result.
6. Clean up: run `terraform destroy` and delete `tfplan`.

## Common mistakes

- Reading only the summary line, or only the first screen, and missing a `-/+` further down.
- Mixing up `-/+` (destroy first, then create) and `+/-` (create first, then destroy).
- Expecting `terraform apply tfplan` to ask for confirmation. It does not.
- Thinking `(known after apply)` is an error. It means the value will exist only once the object does.
- Treating `-refresh-only` as a way to fix infrastructure. It only updates state to match reality.

## Key terms

- **Update in-place** (`~`): the object is changed without being recreated.
- **Replacement** (`-/+` or `+/-`): the object is destroyed and created again.
- **forces replacement**: the marker on the argument that makes a replacement necessary.
- **(known after apply)**: a value that will exist only after the change.
- **Saved plan**: a plan file from `-out`, applied exactly with `terraform apply tfplan`.
- **Refresh**: reading real objects before planning.
