# The lifecycle block: create_before_destroy, prevent_destroy, ignore_changes and replace_triggered_by

By default Terraform follows simple rules: when an argument can't be updated in place, it destroys the old object and then creates the new one; it destroys whatever the configuration no longer describes; and it corrects every difference it finds between the configuration and the real object. Usually that is what you want. The `lifecycle` meta-argument block lets you change those rules for one resource.

Think of lifecycle settings as house rules for a builder: put up the new fence before removing the old one, and never knock down the bearing wall.

## create_before_destroy

```hcl
lifecycle {
  create_before_destroy = true
}
```

When a change forces replacement, Terraform normally **destroys first, then creates**. For a server or container that serves traffic, that leaves a gap. With `create_before_destroy = true`, Terraform **creates the replacement first**, then destroys the old object. The plan shows the symbol `+/-` and the words "create replacement and then destroy".

The catch: for a moment, both objects exist. If the name must be unique, the create fails. With a fixed container name, Docker refuses:

```text
Error: Unable to create container: ... Conflict. The container name
"/demo-cbd-web" is already in use ...
```

So pair `create_before_destroy` with names that change on replacement, for example a name with a `random_id` suffix, or let the provider generate the name.

## prevent_destroy

```hcl
lifecycle {
  prevent_destroy = true
}
```

Any plan that would destroy this object **fails**, including `terraform destroy` and a replacement:

```text
Error: Instance cannot be destroyed

Resource docker_volume.data has lifecycle.prevent_destroy set, but the plan
calls for this resource to be destroyed.
```

Use it for databases, storage volumes and anything whose loss means lost data. Know its limit: the protection lives in the configuration. If someone deletes the resource block, or the `prevent_destroy` line, the protection goes with it, and the next plan can destroy the object. It is a guard against accidents, not an access control.

## ignore_changes

```hcl
lifecycle {
  ignore_changes = [env]
}
```

`ignore_changes` takes a list of attributes that Terraform should not correct. Changes to them, made outside Terraform or in the configuration after creation, are ignored in future plans. Typical uses: tags that another system adds, or a value that an autoscaler changes. The special value `all` ignores every attribute: Terraform creates the object and then leaves it alone.

Use it narrowly. Every ignored attribute is a place where your configuration no longer describes reality.

## replace_triggered_by

```hcl
lifecycle {
  replace_triggered_by = [terraform_data.release]
}
```

`replace_triggered_by` replaces this resource whenever one of the listed resources, or attributes, changes. A common pattern stores a release number in a `terraform_data` resource and lists it here, so a new release replaces the container even though none of the container's own arguments changed. The plan says the resource "will be replaced due to changes in replace_triggered_by".

Note that `replace_triggered_by` accepts resources and their attributes, not plain variables. That is why the release number goes through a `terraform_data` resource: the variable changes the resource's input, the resource changes, and the change triggers the replacement.

## action_trigger

Since Terraform 1.14, a lifecycle block can also contain `action_trigger` blocks. They run **actions**, which are operations a provider defines, on lifecycle events such as after a resource is created or updated. Which actions exist depends on the provider, so check its documentation before relying on one.

## Literal values only

Lifecycle arguments are read before Terraform evaluates expressions, so they can't use variables or computed expressions: `create_before_destroy` and `prevent_destroy` must be literal `true` or `false`, and `ignore_changes` and `replace_triggered_by` list attribute or resource references. A variable fails:

```text
Error: Variables not allowed

  on main.tf line 4, in resource "docker_volume" "v":
   4:     prevent_destroy = var.protect

Variables may not be used here.
```

If you need protection in production but not in a test environment, use separate configurations or modules, not a variable.

## Worked example

A web container is replaced on every release. With the defaults, each release causes a short outage between destroy and create. The team adds `create_before_destroy = true`, gives the container a name with a random suffix that changes with the release, and adds `replace_triggered_by` pointing at a `terraform_data` that holds the release number. The data volume gets `prevent_destroy = true`. A release now builds the new container, then removes the old one, and an accidental `terraform destroy` stops at the volume.

## Try it

You need Terraform and Docker.

1. Create an nginx container with a fixed name and `create_before_destroy = true`, and a `docker_volume` with `prevent_destroy = true`. Apply.
2. Change an `env` value on the container and apply. Read the name conflict error.
3. Run `terraform destroy` and read the "Instance cannot be destroyed" error.
4. Add `ignore_changes = [env]` to the container, change `env` again, and confirm the plan shows no changes.
5. Clean up: remove the `prevent_destroy` line, then run `terraform destroy`.

## Common mistakes

- Using `create_before_destroy` with a fixed unique name, then hitting a name conflict.
- Believing `prevent_destroy` protects an object after its resource block is deleted.
- Setting a lifecycle argument from a variable. Only literal values are allowed.
- Using `ignore_changes = all` as a quick fix for noisy plans, then wondering why changes don't apply.
- Expecting `replace_triggered_by` to accept a plain variable. It takes resources or their attributes.

## Key terms

- **lifecycle**: a meta-argument block that changes how Terraform creates, replaces and destroys one resource.
- **create_before_destroy**: build the replacement first.
- **prevent_destroy**: fail any plan that would destroy the object.
- **ignore_changes**: attributes Terraform won't correct.
- **replace_triggered_by**: replace when another resource changes.
