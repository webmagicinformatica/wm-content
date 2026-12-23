# Lab: A map-reduce word count with retries and an exit handler

**Goal:** build a small map-reduce job: a split step produces three texts, a count step fans out over them, a reduce step adds up the counts, a retry recovers a failing item, and an exit handler reports the result.

**Where and cost:** your local kind cluster `argo-lab`, on your own computer or in a GitHub Codespace. About 20 minutes. Free.

**Before you start:** continue with Argo Workflows in the `argo` namespace from the previous lab, with the UI port-forward running (`kubectl -n argo port-forward svc/argo-server 2746:2746`) and https://localhost:2746 open.

## Write the split step

1. Create a file `wordcount.yaml` and start it with the workflow header, the exit handler setting and the DAG:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Workflow
   metadata:
     generateName: wordcount-
   spec:
     entrypoint: main
     onExit: exit-handler
     templates:
     - name: main
       dag:
         tasks:
         - name: split
           template: split
         - name: count
           template: count
           depends: split
           withParam: "{{tasks.split.outputs.parameters.texts}}"
           arguments:
             parameters:
             - name: text
               value: "{{item}}"
         - name: reduce
           template: reduce
           depends: count
           arguments:
             parameters:
             - name: counts
               value: "{{tasks.count.outputs.parameters.words}}"
   ```

   `withParam` fans `count` out over the JSON list from `split`. Because `reduce` depends on `count`, it waits for every item. `{{tasks.count.outputs.parameters.words}}` gives a JSON list of every item's `words` output.

2. Add the `split` template under `templates`, at the same indentation as `main`. It is a Python script that writes a JSON list of three texts to a file and outputs the file as the parameter `texts`:

   ```yaml
     - name: split
       script:
         image: python:alpine3.23
         command: [python]
         source: |
           import json
           texts = ["the quick brown fox", "flaky jumps over the lazy dog", "argo runs every step in a pod"]
           with open("/tmp/texts.json", "w") as f:
               json.dump(texts, f)
       outputs:
         parameters:
         - name: texts
           valueFrom:
             path: /tmp/texts.json
   ```

## Add the count step with a retry

3. Add the `count` template. It counts the words of its text, saves the number as the output parameter `words`, and retries up to two times:

   ```yaml
     - name: count
       inputs:
         parameters:
         - name: text
       retryStrategy:
         limit: "2"
       script:
         image: python:alpine3.23
         command: [python]
         source: |
           import sys
           text = """{{inputs.parameters.text}}"""
           if text.startswith("flaky") and {{retries}} == 0:
               print("simulated failure on the first try")
               sys.exit(1)
           words = len(text.split())
           print(f"{words} words in: {text}")
           with open("/tmp/words.txt", "w") as f:
               f.write(str(words))
       outputs:
         parameters:
         - name: words
           valueFrom:
             path: /tmp/words.txt
   ```

   `{{retries}}` is the attempt number, starting at 0. The item that starts with `flaky` fails on its first try, like a flaky network call, so you always see a retry. A real failure would be random; you could use `random.choice([0, 1])` instead, but then a run might not fail at all.

## Add the reduce step and the exit handler

4. Add the `reduce` template. It parses the JSON list of counts and prints the total:

   ```yaml
     - name: reduce
       inputs:
         parameters:
         - name: counts
       script:
         image: python:alpine3.23
         command: [python]
         source: |
           import json
           counts = json.loads('''{{inputs.parameters.counts}}''')
           print("counts:", counts)
           print("total words:", sum(int(c) for c in counts))
   ```

5. Add the exit handler template, which runs after everything else whatever the result:

   ```yaml
     - name: exit-handler
       container:
         image: busybox
         command: [sh, -c]
         args: ["echo workflow {{workflow.name}} finished with status {{workflow.status}}"]
   ```

## Run it and read the results

6. Submit and watch:

   ```bash
   argo submit -n argo --watch wordcount.yaml
   ```

   The `split` node succeeds, then three `count` nodes start together. One of them shows a failed child and then a succeeded one. Then `reduce` runs, and finally the `onExit` node. The workflow ends `Succeeded`. The first run takes a minute or two while the Python image downloads.

7. Read the whole run as a tree:

   ```bash
   argo get -n argo @latest
   ```

   Under `count`, the item for the `flaky` text has two children: the first attempt marked failed and the second marked succeeded.

8. Read the logs:

   ```bash
   argo logs -n argo @latest
   ```

   Look for `simulated failure on the first try`, a line such as `6 words in: flaky jumps over the lazy dog`, the `reduce` lines ending in `total words: 17`, and the exit handler line `workflow wordcount-xxxxx finished with status Succeeded`.

9. In the UI, open **Workflows**, choose your `wordcount-...` workflow and look at the graph. Select the retried `count` node and read its **SUMMARY** tab: the node and its attempts are listed with their phases. Select the `reduce` node and open its logs from the node panel to see the total. The exit handler appears as a separate `onExit` node.

10. Optional: add `parallelism: 1` under `spec`, submit again, and see the three `count` pods run one after another.

## Check your work

- `argo list -n argo` shows the `wordcount-...` workflow as `Succeeded`.
- The graph and `argo get` show a `count` item with a failed attempt followed by a successful retry.
- The `reduce` log prints `total words: 17`.
- The exit handler's log line ends with `Succeeded`.

## Clean up

- Delete the workflows: `argo delete -n argo --all`.
- Keep Argo Workflows installed for the Argo Events labs, where a webhook starts a workflow. If your computer needs the memory now, delete the namespace with `kubectl delete namespace argo` and reinstall from the quick start later.
- Stop the port-forward with Ctrl+C when you are done.
