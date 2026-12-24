# Custom conditions: validation, preconditions, postconditions and check blocks

Every configuration makes assumptions: that a port is in a sensible range, that an image is the one you expect, that a network exists, that a service answers after it is deployed. When an assumption is wrong, Terraform may still plan and apply happily, and the problem shows up later, somewhere else. **Custom conditions** let you write those assumptions down, so Terraform checks them and fails, or warns, with a message you wrote.

There are four kinds, and the main difference is **when** each runs and **whether it blocks** the run. A kitchen is a good picture: validation checks the order form, a precondition checks the ingredients, a postcondition tastes the dish, and a check block is the regular hygiene inspection.

## Variable validation: the order form

```hcl
variable "external_port" {
  type    = number
  default = 8093

  validation {
    condition     = var.external_port >= 8000 && var.external_port <= 8999
    error_message = "The external port must be between 8000 and 8999."
  }
}
```

A `validation` block holds a `condition` that must be true and an `error_message` shown when it isn't. It is checked during plan, before anything that uses the value is planned. A bad value stops the run:

```text
Error: Invalid value for variable

var.external_port is 80

The external port must be between 8000 and 8999.
```

Use validation for rules about **input**: ranges, allowed values, formats. A variable can have several validation blocks, one per rule, so each failure gets its own message. Keep each condition simple; a long condition with several checks joined together gives one vague message for many different mistakes.

## Preconditions: the ingredients

A `precondition` lives inside a `lifecycle` block of a resource or data source, or inside an `output` block. It is checked **before** that object is planned. It is the right place for assumptions about *other* objects or values the resource relies on:

```hcl
resource "docker_image" "web" {
  name = var.image

  lifecycle {
    precondition {
      condition     = startswith(var.image, "nginx:")
      error_message = "Only nginx images are allowed."
    }
  }
}
```

A failure reads `Error: Resource precondition failed`, followed by your message.

## Postconditions: tasting the dish

A `postcondition` is checked **after** the object is planned, or after it is applied if the values are only known then. It is for guarantees about the **result**, for example that an image is built for the right architecture, or that a container is on the expected network. Inside a postcondition, `self` refers to the object itself:

```hcl
lifecycle {
  postcondition {
    condition     = self.network_mode == "bridge"
    error_message = "The container must use bridge networking."
  }
}
```

A failure reads `Error: Resource postcondition failed`. Like validation and preconditions, it **stops the run** with your message. Anything that depends on the failed object is not created.

## Check blocks: the inspection

A `check` block sits at the top level of a configuration. It contains one or more `assert` blocks and, optionally, its own **scoped data source** that only the check uses:

```hcl
check "shared_network" {
  data "docker_network" "shared" {
    name = "demo-shared"
  }

  assert {
    condition     = data.docker_network.shared.driver == "bridge"
    error_message = "The shared network must use the bridge driver."
  }
}
```

The key difference: a check **warns without blocking**. A failed assertion prints `Warning: Check block assertion failed`, and even an error in the scoped data source, such as a missing network, becomes a warning. The plan or apply still completes. That makes check blocks good for continuous health checks: is the service reachable, is a certificate still valid, does a shared resource still look right.

## Which one to use

- A rule about an input value: **validation**.
- An assumption that must hold before an object is planned: **precondition**.
- A guarantee about an object's result, using `self`: **postcondition**.
- Something worth reporting but not worth stopping for: **check**.

## With terraform test

Conditions pair well with `terraform test`. A test run can deliberately pass a bad value and use `expect_failures` to confirm that the right validation or check fails, so your guard rails are themselves tested. One limit: `expect_failures` can't point at a resource inside a module.

## Worked example

A module that runs a web container gets four guards: validation keeps the port between 8000 and 8999, a precondition rejects images that aren't nginx, a postcondition confirms bridge networking, and a check warns when a shared network is missing. A caller who passes port 80 gets a clear error before anything changes, and the missing-network warning appears in every plan until someone fixes it.

## Try it

You need Terraform and Docker.

1. Save the variable, image and a container with the postcondition above, plus the check block. Use `kreuzwerker/docker` `~> 4.7`. Run `terraform init`.
2. Run `terraform plan -var external_port=80` and read the validation error.
3. Run `terraform apply` and read the check warning about the missing network. The apply still completes.
4. Change the postcondition to expect `"host"` and run `terraform plan`. Read the postcondition error.
5. Clean up: run `terraform destroy`.

## Common mistakes

- Expecting a check block to stop a bad apply. It only warns.
- Using `self` in a precondition. `self` belongs in postconditions.
- Putting rules about other resources into variable validation instead of a precondition.
- Writing a vague `error_message`. Say what is wrong and what a correct value looks like.
- Pointing `expect_failures` at a resource inside a module in a test.

## Key terms

- **validation**: a rule on a variable's value, checked during plan.
- **precondition**: checked before an object is planned.
- **postcondition**: checked after an object is planned or applied; uses `self`.
- **check block**: top-level assertions that warn without blocking.
- **Scoped data source**: a data source inside a check block, used only by that check.
