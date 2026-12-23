# DAG templates: tasks, dependencies and depends logic

Think of cooking dinner. You can chop vegetables while the water boils, but you can't serve until both are done. Nobody writes that as rows of steps. You just know what each job needs first. A **DAG template** in Argo Workflows works the same way: you say what each task depends on, and Argo works out the order.

## What a DAG template is

DAG stands for **directed acyclic graph**:

- **Directed**: each edge has a direction, from the task that must finish first to the task that waits for it.
- **Acyclic**: there are no loops. A task can never end up waiting for itself.

A DAG template has a `dag` field with a list of `tasks`. Each task has a `name`, the `template` it runs, optional `arguments`, and its dependencies. A task with no dependencies starts as soon as the DAG starts, so a DAG can have several starting points.

## How Argo decides when a task runs

Argo checks each task's dependencies. A task runs as soon as its dependencies are satisfied. Tasks that don't depend on each other run in parallel, without you grouping them. That gives you as much parallel work as the graph allows.

## The classic diamond

```yaml
- name: diamond
  dag:
    tasks:
    - name: A
      template: echo
    - name: B
      depends: "A"
      template: echo
    - name: C
      depends: "A"
      template: echo
    - name: D
      depends: "B && C"
      template: echo
```

A runs first. When A finishes, B and C start together. D waits for both. Drawn out, it's a diamond: one box, two side by side, one box.

## dependencies and depends

There are two ways to state what a task waits for.

**`dependencies`** is a list of task names:

```yaml
dependencies: [B, C]
```

The task runs when every listed task has succeeded (or was skipped or daemoned). If one of them fails, the task does not run.

**`depends`** is a boolean expression. You can name a task's result and combine results with `&&` (and), `||` (or) and a not operator:

```yaml
depends: "A.Succeeded && (B.Failed || C.Skipped)"
```

The results you can test are:

| Result | Meaning |
|---|---|
| `.Succeeded` | The task finished with no error |
| `.Failed` | The task exited with a non-zero exit code |
| `.Errored` | The task had an error other than a non-zero exit code |
| `.Skipped` | The task's `when` condition was false |
| `.Omitted` | The task's own `depends` condition was false |
| `.Daemoned` | The task is a daemon and is not pending |

A bare task name, such as `depends: "A"`, means `A.Succeeded || A.Skipped || A.Daemoned`. So `dependencies: [A, B, C]` is the same as `depends: "A && B && C"`.

Rules to remember:

- You can't mix `dependencies` and `depends` in the same DAG.
- The task-level `continueOn` field is not available with `depends`. Test `.Failed` in the expression instead.
- `depends` is the newer, more flexible form, so prefer it for new work.

## Worked example: run a clean-up even when a check fails

You want D to run after B, and after C whatever C's outcome:

```yaml
- name: D
  depends: "B && (C.Succeeded || C.Failed)"
  template: echo
```

If C exits with an error code, D still runs. With `dependencies: [B, C]`, D would be omitted instead. A task that is not run because its `depends` was false shows the phase `Omitted`.

## failFast

By default, a DAG **fails fast**. When a task fails and nothing handles that failure, Argo starts no new tasks, waits for the running ones to finish and marks the DAG `Failed`. Set `failFast: false` on the `dag` and the other branches run to completion, whatever happens elsewhere:

```yaml
dag:
  failFast: false
  tasks: [...]
```

Either way, a DAG whose final tasks could not run because of a failure ends `Failed` (or `Error` if one of the failures was an error).

## Steps or DAG

| | Steps | DAG |
|---|---|---|
| You write | Rows of groups by hand | Each task's dependencies |
| Order comes from | The list position | The graph Argo works out |
| Best for | Simple, mostly linear pipelines | Many cross dependencies |

Both can call the same templates, and each can call the other. A DAG task can run a steps template, and the other way round.

## Try it

You need Argo Workflows in the `argo` namespace from the earlier labs.

1. Save the diamond as a Workflow with an `echo` container template (`busybox`, `echo` with a message parameter) and entrypoint `diamond`.
2. Submit it: `argo submit -n argo --watch diamond.yaml`.
3. Run `argo get -n argo @latest` and compare the start times of B and C.
4. Open the workflow in the UI and look at the graph view.
5. Clean up: `argo delete -n argo --all`.

## Exam tips

- A DAG task runs as soon as its dependencies are satisfied; independent tasks run in parallel.
- `dependencies` is a list; `depends` is an expression with `.Succeeded`, `.Failed`, `.Errored`, `.Skipped`, `.Omitted` and `.Daemoned`.
- A bare name in `depends` means succeeded, skipped or daemoned.
- You can't use `dependencies` and `depends` together, and task-level `continueOn` is not available with `depends`.
- DAGs fail fast by default; `failFast: false` lets other branches finish.

## Key terms

- **DAG**: directed acyclic graph, a set of tasks joined by one-way edges with no loops.
- **Task**: one entry in a DAG template that runs a template.
- **dependencies**: a list of tasks that must succeed first.
- **depends**: a boolean expression over task results.
- **Omitted**: the phase of a task whose `depends` condition was false.
- **failFast**: a DAG setting that stops new tasks after an unhandled failure (on by default).
