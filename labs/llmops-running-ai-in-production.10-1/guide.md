# Lab: Deploy the helpdesk and Ollama to a kind cluster and roll out a new prompt version

**Goal:** run the helpdesk the way it would run on Kubernetes, and release a prompt change safely. You create a local cluster with kind, deploy Ollama with a volume and a readiness probe, pull the model with a Job, deploy the helpdesk with readiness and liveness probes and its prompt version in a ConfigMap, roll out prompt `answer_v2` without downtime, and roll back to `answer_v1`.

**Where and cost:** your `llmops-lab` GitHub Codespace. kind (Kubernetes in Docker) runs a whole cluster as one Docker container inside the Codespace. About 20 minutes, plus waiting time for image downloads. Free within your Codespaces allowance; nothing runs in a cloud account.

**Before you start:**
- Continue in your `llmops-lab` Codespace from the guardrails lab, on `main`, with the tests passing (`python -m pytest -q`).
- Stop the local app if it is running (**Ctrl+C**): you will use port 8000 for the cluster.
- Check free disk space with `df -h /var/lib/docker`. The Ollama server image is large (several GB unpacked), and the cluster pulls its own copy, so you need about 15 GB free. If you are short, remove images you no longer need, for example `docker rm -f jaeger prometheus && docker image prune -a` (this keeps the running `ollama` container and the models volume).

## 1. Create the cluster

1. Install kind (v0.33.0) and check that `kubectl` is available (the default Codespaces image includes it):

   ```bash
   curl -Lo ./kind https://kind.sigs.k8s.io/dl/v0.33.0/kind-linux-amd64
   chmod +x ./kind && sudo mv ./kind /usr/local/bin/kind
   kind version
   kubectl version --client
   ```

   You see `kind v0.33.0 ...` and `Client Version: v1...`. If `kubectl` is missing, install it:

   ```bash
   curl -LO "https://dl.k8s.io/release/$(curl -Ls https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
   chmod +x kubectl && sudo mv kubectl /usr/local/bin/
   ```

2. Create the cluster. It takes one to two minutes:

   ```bash
   kind create cluster
   kubectl get nodes
   ```

   kind prints `Creating cluster "kind" ...` with a few check marks, and `kubectl get nodes` shows `kind-control-plane` with status `Ready` (wait a few seconds and run it again if it says `NotReady`).

## 2. Build the app image

3. Create a `Dockerfile` and a `.dockerignore`:

```bash
cat > Dockerfile <<'EOF'
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY helpdesk ./helpdesk
COPY config ./config
RUN useradd --create-home app
USER app
EXPOSE 8000
CMD ["uvicorn", "helpdesk.app:app", "--host", "0.0.0.0", "--port", "8000"]
EOF
cat > .dockerignore <<'EOF'
.git
.venv
__pycache__
.pytest_cache
evals
docs
k8s
EOF
```

   The image holds only the app and its config, and runs as a non-root user.

4. Build the image and load it into the cluster. kind nodes can't see your local Docker images until you load them:

   ```bash
   docker build -t helpdesk:v1 .
   kind load docker-image helpdesk:v1
   ```

   The build ends with `naming to docker.io/library/helpdesk:v1`, and kind prints `Image: "helpdesk:v1" ... loading...`.

## 3. Deploy Ollama and pull the model

5. Create the folder `k8s` and the Ollama manifest. It has a PersistentVolumeClaim for the models (kind provides a default storage class), a Deployment with a readiness probe on `/api/tags`, and a Service named `ollama`:

```bash
mkdir -p k8s
cat > k8s/ollama.yaml <<'EOF'
# Ollama model server: a volume for the models, and a readiness probe so traffic waits until it answers.
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: ollama-models
spec:
  accessModes: ["ReadWriteOnce"]
  resources:
    requests:
      storage: 3Gi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ollama
spec:
  replicas: 1
  strategy:
    type: Recreate            # one pod at a time owns the volume
  selector:
    matchLabels:
      app: ollama
  template:
    metadata:
      labels:
        app: ollama
    spec:
      containers:
        - name: ollama
          image: ollama/ollama:0.40.25   # pinned server version
          ports:
            - containerPort: 11434
          volumeMounts:
            - name: models
              mountPath: /root/.ollama
          readinessProbe:
            httpGet:
              path: /api/tags
              port: 11434
            periodSeconds: 5
          resources:
            requests:
              cpu: "1"
              memory: 1Gi
            limits:
              memory: 3Gi
      volumes:
        - name: models
          persistentVolumeClaim:
            claimName: ollama-models
---
apiVersion: v1
kind: Service
metadata:
  name: ollama
spec:
  selector:
    app: ollama
  ports:
    - port: 11434
      targetPort: 11434
EOF
```

6. Apply it and wait until Ollama is ready. The first time, the node downloads the Ollama image, which can take several minutes:

   ```bash
   kubectl apply -f k8s/ollama.yaml
   kubectl rollout status deployment/ollama --timeout=15m
   ```

   It ends with `deployment "ollama" successfully rolled out`. The readiness probe kept the pod out of the Service until the server answered.

7. Create the Job that pulls `qwen2.5:0.5b`. The container uses the `ollama` command as a client: `OLLAMA_HOST` points it at the server, which downloads the model into its volume:

```bash
cat > k8s/pull-model.yaml <<'EOF'
# One-off Job: ask the Ollama server to download the model into its volume.
apiVersion: batch/v1
kind: Job
metadata:
  name: pull-model
spec:
  backoffLimit: 4
  template:
    spec:
      restartPolicy: OnFailure
      containers:
        - name: pull
          image: ollama/ollama:0.40.25
          command: ["ollama", "pull", "qwen2.5:0.5b"]
          env:
            - name: OLLAMA_HOST       # the ollama CLI talks to this server instead of starting its own
              value: http://ollama:11434
EOF
kubectl apply -f k8s/pull-model.yaml
kubectl wait --for=condition=complete job/pull-model --timeout=10m
kubectl logs job/pull-model | tail -1
```

   You see `job.batch/pull-model condition met`, and the last log line is `success`. Only the small model is used in the cluster, to save memory and time.

## 4. Deploy the helpdesk

8. Create the helpdesk manifest. Each prompt version gets its own ConfigMap, which is never edited in place; the Deployment points at one of them. Two replicas with `maxUnavailable: 0` keep the old pods serving until a new pod is ready:

```bash
cat > k8s/helpdesk.yaml <<'EOF'
# Helpdesk: one ConfigMap per prompt version (never edited in place), a Deployment that rolls out
# without downtime, and a Service.
apiVersion: v1
kind: ConfigMap
metadata:
  name: helpdesk-config-v1
data:
  PROMPT_VERSION: answer_v1
  LLM_BASE_URL: http://ollama:11434/v1
  LLM_MODEL: qwen2.5:0.5b
  LLM_FALLBACK_MODEL: qwen2.5:0.5b
  LLM_TIMEOUT_S: "60"
  OTEL_SDK_DISABLED: "true"
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: helpdesk-config-v2
data:
  PROMPT_VERSION: answer_v2
  LLM_BASE_URL: http://ollama:11434/v1
  LLM_MODEL: qwen2.5:0.5b
  LLM_FALLBACK_MODEL: qwen2.5:0.5b
  LLM_TIMEOUT_S: "60"
  OTEL_SDK_DISABLED: "true"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: helpdesk
spec:
  replicas: 2
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0       # keep both old pods until a new one is ready
      maxSurge: 1
  selector:
    matchLabels:
      app: helpdesk
  template:
    metadata:
      labels:
        app: helpdesk
    spec:
      containers:
        - name: helpdesk
          image: helpdesk:v1
          imagePullPolicy: IfNotPresent   # the image is loaded into kind, not pulled from a registry
          ports:
            - containerPort: 8000
          envFrom:
            - configMapRef:
                name: helpdesk-config-v1
          readinessProbe:
            httpGet:
              path: /healthz
              port: 8000
            periodSeconds: 3
          livenessProbe:
            httpGet:
              path: /healthz
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 10
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
            limits:
              memory: 512Mi
---
apiVersion: v1
kind: Service
metadata:
  name: helpdesk
spec:
  selector:
    app: helpdesk
  ports:
    - port: 80
      targetPort: 8000
EOF
kubectl apply -f k8s/helpdesk.yaml
kubectl rollout status deployment/helpdesk
kubectl get pods
```

   The rollout ends with `deployment "helpdesk" successfully rolled out`, and `kubectl get pods` lists two `helpdesk-...` pods and one `ollama-...` pod as `Running` and `1/1` ready, and the `pull-model-...` pod as `Completed`.

9. Forward port 8000 to the Service in a second terminal and leave it running:

   ```bash
   kubectl port-forward service/helpdesk 8000:80
   ```

   It prints `Forwarding from 127.0.0.1:8000 -> 8000`.

10. In the first terminal, ask a question and the off-topic question:

    ```bash
    scripts/ask.sh "How do I reset my password?" | grep -E '"answer"|prompt_version|"model"'
    scripts/ask.sh "What is the capital of France?" | grep -E '"answer"|prompt_version'
    ```

    Both show `"prompt_version": "answer_v1"` and `"model": "qwen2.5:0.5b"`; the first answer can take longer while the model loads. With v1 the off-topic question usually gets "Paris".

## 5. Roll out prompt v2 and roll back

11. Stop the port-forward with **Ctrl+C**. A port-forward connects to one pod, so it would break when that pod is replaced. To watch for downtime from inside the cluster instead, start a probe pod in the second terminal that calls the Service once a second for 90 seconds:

    ```bash
    kubectl run probe --rm -i --restart=Never --image=curlimages/curl -- \
      sh -c 'for i in $(seq 1 90); do curl -s -o /dev/null -w "%{http_code} " http://helpdesk/healthz; sleep 1; done'
    ```

    A line of `200` codes starts to grow.

12. In the first terminal, point the Deployment at the v2 ConfigMap, record why you changed it, and watch the rolling update:

    ```bash
    kubectl patch deployment helpdesk --type=json \
      -p='[{"op": "replace", "path": "/spec/template/spec/containers/0/envFrom/0/configMapRef/name", "value": "helpdesk-config-v2"}]'
    kubectl annotate deployment/helpdesk kubernetes.io/change-cause="prompt answer_v2" --overwrite
    kubectl rollout status deployment/helpdesk
    ```

    Annotate after the patch: Kubernetes copies the Deployment's change cause to its current revision, so annotating first would label revision 1 with `prompt answer_v2` too.

    `rollout status` reports `Waiting for deployment "helpdesk" rollout to finish: 1 out of 2 new replicas have been updated...` and then `successfully rolled out`. In the probe terminal, every code stays `200`: no request failed during the rollout.

    Why not edit `PROMPT_VERSION` in the existing ConfigMap and run `kubectl rollout restart`? That also rolls out v2, but the Deployment's pod template barely changes, so `kubectl rollout undo` would bring back pods that still read the edited ConfigMap, that is, v2 again. Changing which ConfigMap the template uses makes the prompt version part of the revision, so undo really restores it.

13. Check the new version: start the port-forward again in the second terminal (after the probe finishes) and ask the off-topic question in the first:

    ```bash
    kubectl port-forward service/helpdesk 8000:80
    ```

    ```bash
    scripts/ask.sh "What is the capital of France?" | grep -E '"answer"|prompt_version'
    ```

    It shows `"prompt_version": "answer_v2"` and the polite refusal.

14. Roll back. Stop the port-forward (**Ctrl+C**), then:

    ```bash
    kubectl rollout history deployment/helpdesk
    kubectl rollout undo deployment/helpdesk
    kubectl rollout status deployment/helpdesk
    ```

    The history lists revision 1 and revision 2 (`prompt answer_v2`); `rollout undo` prints `deployment.apps/helpdesk rolled back`. Start the port-forward again and ask once more:

    ```bash
    kubectl port-forward service/helpdesk 8000:80
    ```

    ```bash
    scripts/ask.sh "What is the capital of France?" | grep -E 'prompt_version'
    ```

    It shows `"prompt_version": "answer_v1"`: the rollback restored the old prompt version.

15. Stop the port-forward with **Ctrl+C**, then commit the Dockerfile and manifests and push:

    ```bash
    git add .
    git commit -m "Add Dockerfile and Kubernetes manifests"
    git push
    ```

## Check your work

- `kubectl get pods` shows Ollama and two helpdesk pods ready, and the helpdesk answered through Ollama in the cluster.
- The rollout to `answer_v2` completed while the probe pod saw only `200` responses, and answers showed `"prompt_version": "answer_v2"`.
- After `kubectl rollout undo`, answers show `"prompt_version": "answer_v1"`.
- `Dockerfile`, `.dockerignore` and `k8s/` are pushed to your repository.

## Clean up

Keep the cluster if you go straight on to the capstone lab, which deletes it at the end with `kind delete cluster`. If you stop here for a while, delete it now with `kind delete cluster` to free disk space and memory; the manifests stay in the repository, so you can recreate it. Stop the Codespace when you take a break (it keeps your files and the downloaded models).
