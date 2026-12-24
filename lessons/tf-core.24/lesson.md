# What Terraform state is and why it matters

Your configuration says there should be a container called `docker_container.web`. Somewhere, a real container is running. How does Terraform know that *this* container belongs to *that* block, and not to another configuration, or to nobody? The answer is **state**: a file in which Terraform records every object it manages. Almost every Terraform command reads it, and many write it.

Think of state as the builder's site register: it records which wall in the drawing is which wall on the ground.

## What state holds

For each managed resource and data source, state records:

- the **resource address** from the configuration, such as `docker_volume.data` or `docker_volume.by_key["web"]`;
- the **real object's ID**, such as a container ID or a volume name;
- every **attribute** the provider reported, from the name to computed values;
- **metadata**, such as the provider that manages it and the dependencies between resources.

It also holds the configuration's outputs. Here is the start of a real state file, printed with `terraform state pull`:

```json
{
  "version": 4,
  "terraform_version": "1.17.3",
  "serial": 3,
  "lineage": "f8f87318-a673-f84b-f345-2dcfd41569c9",
  "outputs": {},
  "resources": [
    {
      "mode": "managed",
      "type": "docker_network",
      "name": "app",
```

## Why Terraform needs it

- **Mapping.** Configuration describes what you want, by address. Providers work with real IDs. State is the link between the two. Without it, Terraform couldn't tell whether a block's object already exists.
- **Metadata.** When you delete a resource block, the configuration no longer says what that object depended on. State still does, so Terraform can destroy things in a safe order.
- **Performance.** Terraform can plan from the recorded attributes rather than discovering every object from scratch. For large estates, refreshing everything on every run would be slow.
- **Collaboration.** When state is stored in a shared place, everyone and every pipeline works from the same record, instead of each laptop having its own version of the truth.

## State is sensitive

State contains **every attribute**, including secrets: a generated password, a private key, a connection string. Marking a value `sensitive` hides it in plan output, but it is still written to state in **plain text**. Treat the state file like a password file: restrict who can read it, store it encrypted, and never commit it to Git.

## Never edit state by hand

State is JSON, so it is tempting to open it in an editor. Don't. A small mistake can make Terraform lose track of an object or try to recreate it. Instead, use the tools built for the job:

- `terraform state` commands to list, show, move and remove entries;
- `moved` blocks to rename resources;
- `removed` blocks to stop managing an object without destroying it;
- `import` blocks to bring an existing object under management.

## Serial and lineage

Two fields protect state from being overwritten by the wrong copy:

- **serial** goes up by one every time the state changes.
- **lineage** is a unique ID assigned when the state is first created. Every later version of that state keeps it.

If you try to write an older copy over a newer one, or a state from a different configuration, Terraform refuses:

```text
Failed to write state: cannot import state with serial 1 over newer state with serial 4
Failed to write state: cannot import state with lineage "f313ae8e-..." over unrelated state with lineage "b4bff91f-..."
```

## One state per configuration and environment

Each root configuration has its own state, and each environment, such as development and production, should have its own state too. Keeping them separate keeps the **blast radius** small: a mistake in the development state can't touch production, and a run only has to lock and read the objects it manages.

## Worked example

A team keeps one configuration for networking and another for applications, each with separate development and production states. When someone runs a bad apply against application development, the damage is limited to that one state. Production state is untouched, and the networking state, which other configurations rely on, never even gets locked.

## Try it

You need Terraform and Docker.

1. Create a configuration with a `docker_volume` and a `docker_network`, using `kreuzwerker/docker` `~> 4.7`. Run `terraform init` and `terraform apply`.
2. Run `terraform state pull | head -8` and find `serial` and `lineage`.
3. Run `terraform state show docker_volume.data` and compare it with the block in your configuration.
4. Apply a small change and pull again. The serial has gone up.
5. Clean up: run `terraform destroy`.

## Common mistakes

- Thinking `sensitive = true` keeps a value out of state. It only hides it in output.
- Editing `terraform.tfstate` in an editor to fix a problem.
- Committing state files to Git, secrets included.
- Sharing one state between several environments, so every run can affect all of them.
- Deleting the state file to "start fresh". The real objects still exist, and Terraform will try to create duplicates.

## Key terms

- **State**: Terraform's record of the objects it manages.
- **Resource address**: how configuration names an object, such as `docker_volume.data`.
- **serial**: a counter that increases with every state change.
- **lineage**: a unique ID that identifies one state over its whole life.
- **Blast radius**: how much a single mistake can affect.
