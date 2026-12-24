# Drift: refresh-only plans and reconciling changes

Terraform's picture of the world comes from three places: the **configuration** says what should exist, **state** records what Terraform last saw, and **reality** is what is actually running. **Drift** is when reality changes without Terraform: someone clicks in a console, a script changes a setting, or an engineer fixes an incident by hand at 3 a.m. and forgets to update the code.

Drift is someone moving the furniture while you were away. A refresh-only plan updates your floor plan to match the room.

## What a normal plan does

A normal `terraform plan` first **refreshes**: it asks the provider for the current values of every managed object. Then it compares reality with the configuration and proposes changes to put reality **back** to what the code says.

For example, a container was created with `restart = "no"`, and someone ran `docker update --restart=always` on it. A normal plan proposes:

```text
# docker_container.web will be updated in-place
~ restart = "always" -> "no"
```

That is often what you want. But it hides the fact that something changed outside Terraform, and applying it silently undoes someone's fix.

## Refresh-only plans

`terraform plan -refresh-only` shows **only** what changed outside Terraform, and proposes nothing else:

```text
Note: Objects have changed outside of Terraform

Terraform detected the following changes made outside of Terraform since the
last "terraform apply" which may have affected this plan:

  # docker_container.web has changed
  ~ resource "docker_container" "web" {
      ~ restart = "no" -> "always"
```

The note "Objects have changed outside of Terraform" is the signal to stop and think. It appears in refresh-only plans, and Terraform can also show it in normal plans when outside changes are relevant. If an object was deleted outside Terraform, the same note lists it as "has been deleted".

`terraform apply -refresh-only` **accepts** those changes into state. It doesn't touch any infrastructure: it only updates Terraform's record to match reality. After that, the next normal plan compares the updated state with the configuration.

## Three ways to reconcile

Once you know what drifted, decide which side is right:

1. **Reality is wrong: revert it.** Run a normal `terraform apply`. Terraform puts the object back to what the configuration says.
2. **Reality is right: accept it into the code.** Edit the configuration to match, for example `restart = "always"`, and run a plan. It should report `No changes`. Apply if anything remains.
3. **Terraform shouldn't manage it any more.** Replace the resource block with a `removed` block with `destroy = false`, so Terraform forgets the object without destroying it.

Whichever you choose, make it a deliberate decision, ideally recorded in a reviewed pull request, so the reason is kept with the code. After an incident, option 2 is often right, because the hand fix is what kept things running.

The worst option is to ignore the note. The next person to apply will undo the change without knowing it was there.

## terraform refresh is deprecated

Older material uses `terraform refresh`, which updated state straight away with no review. It is deprecated. Use `terraform plan -refresh-only` to see the changes, and `terraform apply -refresh-only` to accept them, so you always review before state changes.

## Detecting drift continuously

Running refresh-only plans by hand only finds drift when someone remembers. **HCP Terraform** has drift detection that runs refresh-only plans on a schedule and reports workspaces whose infrastructure has drifted. In other setups, a scheduled pipeline job that runs `terraform plan -refresh-only` and posts the output gives a similar result. Read the output rather than only counting changes: some providers report small differences, such as an empty map appearing, that aren't meaningful drift.

## When another system owns an attribute

Some drift is expected: an autoscaler changes a count, another tool adds tags. Rather than fighting it on every apply, tell Terraform to leave those attributes alone with `lifecycle { ignore_changes = [...] }`. Use it only for attributes that really belong to someone else; ignoring real drift just hides it.

## Worked example

During an incident, an engineer sets a container's restart policy to `always` by hand. The next morning a scheduled refresh-only plan reports "Objects have changed outside of Terraform" with `restart = "no" -> "always"`. The team agrees the new setting is right, updates the configuration in a pull request, and the plan shows `No changes`. Had they simply applied, the fix would have been reverted.

## Try it

You need Terraform and Docker.

1. Create an nginx container with `restart = "no"` and apply.
2. Run `docker update --restart=always` on the container.
3. Run `terraform plan -refresh-only` and find the note. Then run `terraform plan` and compare.
4. Change the configuration to `restart = "always"` and run `terraform plan`. It reports no changes.
5. Clean up: run `terraform destroy`.

## Common mistakes

- Applying a normal plan without noticing it reverts someone's outside change.
- Using `terraform refresh` instead of the `-refresh-only` options.
- Thinking `apply -refresh-only` changes infrastructure. It only updates state.
- Using `ignore_changes` to silence drift that should be fixed.
- Assuming a refresh-only plan always succeeds. Errors in the configuration, or conditions that reference deleted objects, can still make it fail.

## Key terms

- **Drift**: differences between reality and what Terraform last recorded.
- **Refresh**: reading current values from providers.
- **plan -refresh-only**: shows outside changes and proposes nothing else.
- **apply -refresh-only**: records outside changes in state without changing infrastructure.
- **Drift detection**: scheduled refresh-only plans that report drift.
