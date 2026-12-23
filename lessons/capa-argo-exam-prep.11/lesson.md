# Conditions and loops: when, withItems, withParam and withSequence

A nightly job has to process files for five regions. Tomorrow there might be six, and on Sundays you want to skip the expensive step completely. Writing one step per region, and editing the YAML each time the list changes, doesn't scale. Argo Workflows gives you two tools for this: `when` to decide whether a step runs, and loops to run one step many times.

## when: run a step only if a condition holds

`when` is a condition on a step or a DAG task. If it is true, the step runs. If it is false, the step is **Skipped** and does not create a pod.

The condition is usually built from parameters or from an earlier step's result. The classic example flips a coin:

```yaml
steps:
- - name: flip
    template: flip-coin          # a script that prints heads or tails
- - name: heads
    template: celebrate
    when: "{{steps.flip.outputs.result}} == heads"
  - name: tails
    template: try-again
    when: "{{steps.flip.outputs.result}} == tails"
```

How it works:

1. `flip` runs a script that prints `heads` or `tails`. Argo stores that standard output as `outputs.result`.
2. Before the next group starts, Argo replaces the `{{...}}` reference with the real value, for example `heads == heads`.
3. The condition is evaluated. One of the two steps runs and the other shows `Skipped`.

In a DAG, use `tasks` instead of `steps`: `{{tasks.flip.outputs.result}} == heads`. Conditions support comparison operators such as `==` and `<`, `&&` and `||` to combine them, and `=~` for a regular expression match.

## Loops: one step, many items

A step or task with a loop field is **expanded**: Argo creates one copy of it per item, and by default all copies run in parallel. Inside the step, `{{item}}` holds the current item.

### withItems: a fixed list

```yaml
- - name: process
    template: process-region
    arguments:
      parameters:
      - name: region
        value: "{{item}}"
    withItems: [north, south, east]
```

Items can also be objects. Then you read each field by key:

```yaml
withItems:
- {name: north, size: small}
- {name: south, size: large}
# use "{{item.name}}" and "{{item.size}}"
```

The list is written in the YAML, so it is known before the workflow starts.

### withParam: a list made at run time

`withParam` takes a **JSON array** as a string. The array often comes from an earlier step, which makes the fan-out dynamic:

```yaml
- - name: list-regions
    template: list-regions       # prints ["north","south","east"]
- - name: process
    template: process-region
    arguments:
      parameters:
      - name: region
        value: "{{item}}"
    withParam: "{{steps.list-regions.outputs.result}}"
```

If `list-regions` prints six regions tomorrow, you get six copies without changing the YAML. Each element can be a plain value or an object, just as with `withItems`. The output must be valid JSON, or the step fails before it runs.

### withSequence: a range of numbers

`withSequence` loops over numbers. Its fields are strings:

| Field | Meaning |
|---|---|
| `count` | How many numbers, starting from `start` |
| `start` | The first number (default 0) |
| `end` | The last number, included (use instead of `count`) |
| `format` | A printf-style format for each value, such as `day-%02d` |

`count: "5"` gives 0 to 4. `start: "1"` with `end: "3"` gives 1, 2 and 3. A `format` of `day-%02d` turns 1 into `day-01`.

## parallelism: limit how many run at once

A loop over 500 items would start 500 pods together. That can overload a small cluster, or a database the steps all call. To limit that, set `parallelism` on the template that contains the loop, or on the whole workflow in `spec.parallelism`:

```yaml
- name: main
  parallelism: 2
  steps:
  - - name: process
      template: process-region
      withItems: [north, south, east, west]
```

Now at most two copies run at the same time, and the rest wait their turn.

## Recursion, briefly

A template can call itself. For example, a coin-flip template can call itself again on tails, until it gets heads. Use a `when` condition so that the recursion stops.

## Try it

You need Argo Workflows in the `argo` namespace from the earlier labs.

1. Write a workflow with a steps template whose step uses `withItems: [a, b, c]` and echoes `{{item}}`.
2. Submit it with `argo submit -n argo --watch` and count three nodes.
3. Replace `withItems` with `withSequence: {count: "3"}` and submit again; the items are now 0, 1 and 2.
4. Add `parallelism: 1` to the steps template and watch them run one at a time.
5. Clean up: `argo delete -n argo --all`.

## Exam tips

- A `when` that is false gives the phase `Skipped`; no pod is created.
- `withItems` is a list written in the YAML; `withParam` is a JSON array, often from an earlier step's output, so it can change at run time.
- `withSequence` uses `count` or `end`, plus `start` and `format`; `end` is included.
- Loop copies run in parallel unless `parallelism` limits them.

## Key terms

- **when**: a condition that decides whether a step or task runs.
- **Skipped**: the phase of a step or task whose `when` was false.
- **Expanded step**: a step with a loop field, run once per item.
- **withItems**, **withParam**, **withSequence**: loop over a fixed list, a JSON array, or a number range.
- **parallelism**: the most copies or pods that may run at once in a template or workflow.
