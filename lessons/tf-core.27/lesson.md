# State locking

Two people run `terraform apply` against the same state at the same moment. Each one reads the state, plans, changes real objects and writes a new state. Whichever finishes last overwrites the other's record. Objects that the first run created are now missing from state: they keep running, but Terraform has lost track of them. **State locking** exists to make that impossible.

State locking is the "occupied" sign on a meeting room door.

## How it works

Before any operation that could write state, such as `plan`, `apply`, `destroy`, `import` or a `state` command that changes it, Terraform **takes a lock** on the state. While the lock is held, a second run can't take it. Depending on its options, the second run either **fails at once** or **waits**. When the first run finishes, it releases the lock.

A run holds the lock for its whole life, including while `apply` waits for you to type `yes`. Leaving an apply waiting at the prompt blocks everyone else.

## Which backends lock

Locking is a backend feature, and most commonly used backends support it:

- **local**: an operating-system file lock on the state file;
- **s3**: a native lock file, a `.tflock` object next to the state, turned on with `use_lockfile = true`. Locking with a DynamoDB table is deprecated;
- **azurerm**: blob leases on the state blob;
- **gcs**: a lock object in the bucket;
- **HCP Terraform**: locks workspaces itself.

Not every backend locks, and details differ, so check each backend's documentation before relying on it.

## What a lock conflict looks like

With the s3 backend and `use_lockfile = true`, a second run while an apply is in progress fails like this:

```text
Error: Error acquiring the state lock

Lock Info:
  ID:        4c830100-1cbb-b51f-fc67-f95a3a424e3c
  Path:      tf-state/web/terraform.tfstate
  Operation: OperationTypeApply
  Who:       user@laptop
  Version:   1.17.3
  Created:   (date and time)
```

The **Lock Info** box tells you who holds the lock, what they are doing, with which Terraform version, and since when. Usually the right response is simply to wait, or to ask the person named in `Who`.

## Waiting instead of failing

```text
terraform plan -lock-timeout=5m
```

`-lock-timeout` makes Terraform retry for up to that long. It prints `Acquiring state lock. This may take a few moments...` and continues as soon as the lock is free. This is useful in pipelines, where two jobs may overlap by a few seconds.

## -lock=false

Most commands accept `-lock=false`, which skips locking entirely. That reopens exactly the problem locking solves. Don't use it for anything that writes state. Terraform's own error message says that disabling locking is "not recommended".

## A stuck lock: force-unlock

If a run crashes, is killed, or loses its network connection, it may not release the lock. The lock stays, and every later run fails with the same Lock Info. To remove it:

```text
terraform force-unlock LOCK_ID
```

Terraform asks for confirmation, then removes the lock. Use the exact `ID` from the Lock Info box.

Use `force-unlock` **only when you are sure no run is still active**. If the run is in fact still working, for example on a colleague's machine or in a pipeline, unlocking lets a second run write over it, and you are back to the problem locking prevents. Check the `Who` and `Created` fields, ask, and look at running pipeline jobs first. Note that a local state file can't be unlocked by another process; the local lock disappears when the process holding it exits.

## Without locking

If a backend doesn't lock, or someone uses `-lock=false`, two applies can interleave. Typical results are a state that is missing resources one run created, so they are orphaned outside Terraform's control, or a state that records objects the other run destroyed. Recovering means comparing reality with state and importing or removing entries by hand. Locking is far cheaper.

## Worked example

A pipeline job is cancelled halfway through an apply, and the runner is shut down before Terraform can clean up. The next job fails with `Error acquiring the state lock`, and the Lock Info shows the pipeline's user, `OperationTypeApply`, and a time an hour ago. The engineer checks that no job is running, then runs `terraform force-unlock` with that ID, confirms, and re-runs the plan, which also shows whether the interrupted apply left anything half-done.

## Try it

You need Terraform. A remote backend with locking is ideal; the local backend also works on one machine.

1. Add a `terraform_data` resource with a `local-exec` provisioner running `sleep 30`, so the apply takes a while.
2. In one terminal, run `terraform apply` and leave it at the prompt, or let it run.
3. In a second terminal, run `terraform plan` and read the Lock Info.
4. Run `terraform plan -lock-timeout=2m` in the second terminal, then let the first run finish, and watch the plan continue.
5. Clean up: run `terraform destroy`.

## Common mistakes

- Running `force-unlock` because a run is slow, while it is still working.
- Using `-lock=false` to get past a lock error.
- Leaving an apply waiting at the `yes` prompt, which holds the lock for everyone.
- Choosing a backend without checking whether it supports locking.
- Setting up DynamoDB locking for new S3 backends instead of `use_lockfile = true`.

## Key terms

- **State lock**: a marker that gives one run exclusive access to the state.
- **Lock Info**: the details of the current lock: ID, path, operation, who and when.
- **-lock-timeout**: how long to wait for a lock before failing.
- **force-unlock**: removes a lock left by a run that is no longer active.
- **use_lockfile**: turns on native locking for the s3 backend.
