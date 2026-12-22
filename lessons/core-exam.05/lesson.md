# Hands-on (performance-based) exams: CKA, LFCS and lab tasks

The clock is running and a terminal is open. The first task asks you to build something on a machine you have never seen. There are no options to choose from and nothing to eliminate. Either the result is there when the time ends, or it is not.

That is a hands-on exam. This page explains how these exams are checked and how to read, pace and verify your work so that it counts.

## What makes a hands-on exam different

A performance-based exam puts you in a real environment and asks you to do real work. Some well-known examples:

- **CKA** (Certified Kubernetes Administrator): you work on Kubernetes clusters from a terminal.
- **LFCS** (Linux Foundation Certified System Administrator): you work on Linux machines.
- **Cloud lab parts**: some cloud certifications add a lab part after a multiple-choice part, run in a temporary cloud project.

| | Multiple-choice exam | Hands-on exam |
|---|---|---|
| What you do | Choose from options | Produce a working result |
| Main skill on the day | Eliminating wrong answers | Verifying your end state |
| Questions or tasks | Similar in size | Vary in size, and some exams show a weight per task |
| Help available | Usually none | Often some documentation (check the rules) |

## How tasks are checked

Most hands-on exams check each task by its **end state**. After the exam, or when you submit, a script looks at the environment and asks questions such as:

- Does the resource, file or user exist?
- Does it have the exact name the task gave?
- Is it in the right place: the right machine, cluster, namespace or project?
- Does it have every setting the task listed?
- Is the requested output saved at the requested path, with the right content?

The checker does not see your commands. Clicking in a console, typing a command or copying an example from the documentation all count the same, as long as the end state is correct. That cuts both ways: a small typo in a name means, to the checker, that the thing simply is not there. Scoring rules, including whether partial credit exists, differ by exam, so check the current candidate handbook for yours.

## Read each task fully

Before you type anything, read the whole task and note what the checker will look at. Treat it like a checklist:

1. **Where**: many tasks say which machine, cluster context or project to use. Switch to it first, or your work lands somewhere the checker never looks.
2. **Names**: copy names from the task text instead of typing them.
3. **Settings**: every value the task lists, such as a count, an image, a port or a label.
4. **Output**: if the task says to save a result to a file, the file and its exact path are part of the answer.
5. **Constraints**: words like "do not modify" or "only in" are also checked.

## Manage your time in two passes

Tasks vary in size. A long task early in the list can swallow the time you need for several short ones.

- **First pass**: do the quick tasks you know well, and verify each one before you move on.
- **Flag** a task when it looks long or you get stuck. Write down what you have done so far.
- **Second pass**: return to the flagged tasks with the time that is left.
- If your exam shows a weight for each task, give heavy tasks more of your time than light ones.
- Keep the last few minutes to recheck end states, not to start something new.

## Use the allowed documentation quickly

Many hands-on exams let you use some documentation. Using it quickly is a skill you can practise.

- **Built-in help first**: a command's `--help` flag, `man` pages and, for Kubernetes, `kubectl explain` answer many questions without leaving the terminal.
- **Know the structure** of the allowed documentation before exam day, so you know which page holds the example you need.
- **Copy a working example, then edit it**. It is faster and safer than writing from memory.
- **Check the rules**: which sites and pages are allowed differs by exam and can change. Read the current candidate handbook.

## Practise in the same kind of environment

The exam environment is often a terminal in a browser, on one screen. Your usual aliases, editor settings and shortcuts may not be there, and copy and paste can behave differently. Find this out during practice, not during the exam. Do practice tasks against a timer, start from a fresh environment each time, and verify every task by its end state, just as the checker will.

## Worked example

A typical Kubernetes task: "Using context `lab-cluster`, in namespace `web`, create a deployment named `octo-app` with image `nginx` and 2 replicas. Save the pod names to `/opt/answers/pods.txt`."

```bash
kubectl config use-context lab-cluster

kubectl create deployment octo-app --image=nginx --replicas=2 -n web

kubectl get deployment octo-app -n web
kubectl get pods -n web -l app=octo-app -o name > /opt/answers/pods.txt
cat /opt/answers/pods.txt
```

The first command switches to the context the task named. The second takes the name, image, replica count and namespace straight from the task. Then you verify: the deployment should show 2/2 replicas ready. `kubectl create deployment` labels the pods `app=octo-app`, so the label selector finds them, and `cat` proves the output file is not empty.

## Try it

You need any Linux terminal, such as a cloud browser shell, WSL or a local virtual machine. Nothing here costs money.

1. Set a five-minute timer.
2. Read this task card fully: "Create the directory `~/exam-practice/reports`. Write the full paths of all regular files directly inside `/etc` whose names end in `.conf`, sorted, one per line, to `~/exam-practice/reports/conf-files.txt`."
3. Do the task:

```bash
mkdir -p ~/exam-practice/reports
find /etc -maxdepth 1 -type f -name '*.conf' 2>/dev/null | sort > ~/exam-practice/reports/conf-files.txt
```

4. Verify it like a checker would:

```bash
test -s ~/exam-practice/reports/conf-files.txt && echo "file exists and is not empty"
head -n 5 ~/exam-practice/reports/conf-files.txt
```

You should see the message, then up to five paths that start with `/etc/` and end in `.conf`.

5. Practise built-in help: run `man find` and search for `maxdepth` by typing `/maxdepth` and pressing Enter. Press `q` to quit.
6. Clean up: `rm -r ~/exam-practice`

## Common mistakes

- Working in the wrong machine, context or namespace, so the result exists but not where the checker looks.
- Typing a name by hand and adding a small typo.
- Forgetting the output file, or saving it to a slightly different path.
- Spending half the exam on one hard task while short tasks stay untouched.
- Meeting the browser terminal for the first time on exam day.

## Key terms

- **Performance-based exam**: an exam where you complete tasks in a real environment instead of choosing answers.
- **End state**: what exists in the environment when a task is checked, regardless of how you produced it.
- **Checker**: the automated script that inspects the end state of each task.
- **Context**: in Kubernetes, the saved setting that says which cluster and user your commands target.
- **Candidate handbook**: the exam provider's official rules for the exam, including allowed resources.
