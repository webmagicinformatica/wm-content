# The local backend and the state file

A **backend** decides where Terraform keeps state and how it locks it. If a configuration has no `backend` block, Terraform uses the **local backend**: state lives in a file in your working directory. It is the simplest option and perfect for learning and personal experiments. It is also the reason many teams' first real incident involves a lost or conflicting state file.

Local state is the only copy of the house keys, on your own keyring.

## Where the files are

After the first `terraform apply`, the working directory contains:

- **terraform.tfstate**: the current state, as JSON.
- **terraform.tfstate.backup**: once state changes again, the previous version is kept here. It is one step back, not a history.

```text
$ ls terraform.tfstate*
terraform.tfstate
terraform.tfstate.backup
```

Both files contain the full state, secrets included.

## Locking with file locks

While a run works on the state, the local backend holds an **operating-system file lock** on it. A second run on the same machine and directory can't take the lock and stops:

```text
Error: Error acquiring the state lock

Error message: resource temporarily unavailable
Lock Info:
  ID:        f4999920-ffb0-56fe-5702-f3519513b914
  Path:      terraform.tfstate
  Operation: OperationTypeApply
```

That protects you from two terminals on one machine. It can't protect a file on your laptop from a colleague's run on theirs, because they have their own copy.

## Why it doesn't suit teams

- **One copy on one laptop.** Nobody else can run Terraform against the same infrastructure without that file.
- **No sharing.** Passing the file around by chat or email means copies, and copies diverge.
- **Easy to lose.** A wiped laptop or a deleted folder loses the mapping between your configuration and the real objects. The objects keep running, but Terraform no longer knows them.
- **Secrets on disk.** Every secret in state sits unencrypted in a file on the laptop.
- **Accidentally committed.** A state file in Git puts its secrets in the repository's history, where deleting the file later doesn't remove them.

Every one of these problems has the same cause: the only record of your infrastructure lives on one machine, outside any review or backup process. For any shared infrastructure, use a **remote backend** with locking. If a state file has already been committed, treat every secret in it as exposed and replace those secrets.

## Pulling and pushing

Two commands work on whichever backend is configured, local or remote:

- `terraform state pull` prints the current state to the terminal. Redirect it to a file to keep a copy: `terraform state pull > backup.tfstate`.
- `terraform state push FILE` **overwrites** the stored state with a file. Use it rarely and carefully, for example to recover from a backup. Terraform refuses to push an older serial or a different lineage over the current state, which protects you from the most common mistakes.

## Changing the location

The local backend accepts a `path` argument when you want the file elsewhere:

```hcl
terraform {
  backend "local" {
    path = "state/dev.tfstate"
  }
}
```

After `terraform init` and `apply`, state is written to `state/dev.tfstate` instead of the working directory.

**CLI workspaces** keep separate states for the same configuration. With the local backend, the default workspace uses `terraform.tfstate`, and every other workspace gets its own file under `terraform.tfstate.d`, for example `terraform.tfstate.d/test/terraform.tfstate`.

## .gitignore from day one

State files and the provider cache don't belong in version control. Add these lines to `.gitignore` before the first commit:

```text
*.tfstate
*.tfstate.*
.terraform/
```

Keep `.terraform.lock.hcl` committed: it records provider versions, not state.

## Worked example

A developer builds a test environment from a laptop with the local backend. Months later, a colleague needs to change it, but the state is on the first laptop, which has since been replaced. The containers and networks still exist, but no state knows them. The team spends a day importing everything back. The next project starts with a remote backend, and every project keeps the three ignore lines from the first commit.

## Try it

You need Terraform.

1. Create a configuration with one `terraform_data` resource whose `input` is `"hello"`. Run `terraform init` and `terraform apply`. List `terraform.tfstate*`.
2. Apply once more with `-replace=terraform_data.note` and list the files again. The backup has appeared.
3. Run `terraform state pull > old.tfstate`, apply another replacement, then try `terraform state push old.tfstate`. Read the refusal.
4. Run `terraform workspace new test`, apply, and look inside `terraform.tfstate.d`.
5. Clean up: run `terraform destroy` in both workspaces, switch back with `terraform workspace select default`, delete the `test` workspace with `terraform workspace delete test`, and remove the files.

## Common mistakes

- Committing `terraform.tfstate` to Git, and its secrets with it.
- Thinking `terraform.tfstate.backup` is a full history. It holds only the previous version.
- Using `state push` to "fix" something without a backup and without reading the refusal.
- Relying on local file locks to protect a team. They only work on one machine.
- Deleting state to start over, while the real objects keep running.

## Key terms

- **Backend**: where Terraform stores state and how it locks it.
- **Local backend**: the default; state in a file on the machine running Terraform.
- **terraform.tfstate.backup**: the previous version of local state.
- **state pull / state push**: print the current state, or overwrite it with a file.
- **terraform.tfstate.d**: where the local backend keeps non-default workspace states.
