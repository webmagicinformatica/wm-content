# Data processing with Argo Workflows: fan-out, fan-in and map-reduce

A teacher has three hundred exam papers to mark by Monday. Alone, it takes all weekend. Split the pile between ten teachers, let each mark a stack, then have one person add up the totals, and it's done by lunch. That is the **map-reduce** pattern, and it is how Argo Workflows runs large data jobs: many small pods in parallel, then one step that combines the results.

## The three stages

1. **Split**: one step looks at the input and decides the parts. It writes the list of parts as JSON, for example `["part-0", "part-1", "part-2"]`, and may save each part as a file.
2. **Map (fan-out)**: one task with `withParam` over that list. Argo starts one pod per item, all in parallel unless you limit them.
3. **Reduce (fan-in)**: one step that waits for every map item, reads all their outputs and combines them into one result.

The split step decides the number of parts at run time, which is why the map uses `withParam` (a JSON list from an earlier step) and not `withItems` (a fixed list written in the YAML).

## The DAG

```yaml
- name: main
  dag:
    tasks:
    - name: split
      template: split
    - name: map
      template: count
      depends: split
      withParam: "{{tasks.split.outputs.result}}"
      arguments:
        parameters:
        - name: part
          value: "{{item}}"
    - name: reduce
      template: total
      depends: map
      arguments:
        parameters:
        - name: counts
          value: "{{tasks.map.outputs.parameters.count}}"
```

Here `split` is a script whose standard output, `outputs.result`, is the JSON list. Each `map` item gets one element as `{{item}}`; in this example the `count` template counts the words in its part and writes the number to a file that becomes its output parameter `count`. The `reduce` task depends on `map`, so it starts only after every item has finished.

## Collecting the results

There are two common ways to fan in:

- **Aggregated output parameters**: when each map item has an output parameter `count`, the expression `{{tasks.map.outputs.parameters.count}}` gives a JSON list of all the items' values. The reduce step parses the list and adds it up. This suits small values such as numbers and short strings.
- **Artifacts with a key per item**: for real data, each map item writes its result as a key-only artifact, for example `s3: {key: "{{workflow.name}}/results/{{item}}.json"}`. The reduce step then takes the whole `{{workflow.name}}/results` prefix as one input artifact, which arrives as a directory of files. The `map-reduce` example in the Argo Workflows repository works this way.

Parts can travel the same way: the split step saves each part under its own key, and each map item downloads only its own part.

## Controlling cost and load

A fan-out over ten thousand items can start ten thousand pods. Keep it under control:

- **`parallelism`** on the workflow or on a template limits how many pods run at once; the rest wait their turn.
- **Resource requests and limits** on each container tell the scheduler how much CPU and memory a map pod needs, so the cluster doesn't overcommit.
- **`nodeSelector`, affinity and tolerations** send the map pods to a cheaper node pool, such as spot or preemptible nodes. Pair that with a `retryStrategy`, because those nodes can disappear.

## Very large workflows

A Workflow is a Kubernetes resource stored in etcd, and a resource must stay under about 1 MB. Every node's status is kept in the Workflow, so a fan-out with thousands of items can outgrow it. Argo first compresses the node status. If it is still too large, you can **offload** it to a database: configure `persistence` with PostgreSQL or MySQL in the `workflow-controller-configmap` and set `nodeStatusOffLoad: true`. For very wide jobs, another option is to split the work into child workflows, so no single Workflow has to hold every node.

## Where you see this pattern

- **ETL**: extract files from a source, transform each one in parallel, load the results.
- **Image or video processing**: one pod per file or per batch of frames.
- **Machine learning**: train with different settings in parallel, or score a large dataset in batches.
- **Reports**: one query per region, then one combined report.

## Watching progress

- The **UI graph** shows the fan-out as a row of nodes that turn green as they finish.
- **`argo get`** lists every node with its status and duration, and the workflow's **progress** as `N/M`: completed pods out of the pods so far.
- The workflow controller exposes **Prometheus metrics**, such as counts of workflows by phase, and you can add your own metrics to a template.

## Try it

1. Write the DAG above with three templates: `split` (a Python script printing `json.dumps(["a b", "c d e", "f"])`), `count` (prints the number of words in `{{inputs.parameters.part}}` to `/tmp/count` and outputs it as the parameter `count`), and `total` (parses `{{inputs.parameters.counts}}` as JSON and prints the sum).
2. Submit it with `argo submit -n argo --watch mapreduce.yaml` and watch three map pods run together.
3. Add `parallelism: 1` to the spec, submit again, and see them run one at a time.
4. Clean up with `argo delete -n argo --all`.

## Exam tips

- Dynamic fan-out over a list produced at run time is `withParam`, and the list must be valid JSON.
- A task that depends on a fanned-out task waits for all its items: that is the fan-in.
- `{{tasks.NAME.outputs.parameters.P}}` on a fanned-out task gives a JSON list of every item's value.
- `parallelism` limits how many pods run at once.
- Huge workflows can offload node status to a database with `nodeStatusOffLoad`.

## Key terms

- **Map-reduce**: split work into parts, process them in parallel, then combine the results.
- **Fan-out**: one task becoming many parallel pods, one per item.
- **Fan-in**: one step that waits for all the parallel items and gathers their outputs.
- **Aggregated outputs**: the JSON list of one output from every item of a fanned-out task.
- **Node status offload**: storing a large workflow's node status in a database instead of the resource.
