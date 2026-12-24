# Scenario review: containers and AI data services

Exam questions on containers and data services rarely ask "what is X". They describe a team, a constraint and a goal, then offer four answers that all name real features. The skill is to find the **clue words**, map them to **one feature**, check the constraints (cost, no secrets, no downtime), and notice the **trap**: the right product with the wrong feature. Here are eight worked scenarios from the containers and AI data skill areas.

## Containers

**1. Patched base images.** *"The image must be rebuilt automatically whenever the Python base image gets a security patch. The build agent has no Docker."*
- Clue words: *base image patched*, *no Docker*.
- Answer: an **ACR task** with a **base image update trigger**; ACR Tasks builds in the cloud (`az acr build`), so no local Docker is needed. Tag each run uniquely, for example with `{{.Run.ID}}`.
- If released images must never change: lock them with `az acr repository update --write-enabled false --delete-enabled false`, and deploy by **digest**.
- Trap: a **commit trigger** (it fires on code changes, not base image updates), or relying on `latest`.

**2. Secrets and image pulls on App Service.** *"The container needs a database password. No secrets in code or app settings, and no stored registry credentials."*
- Clue words: *no secrets in settings*, *no registry credentials*.
- Answer: a **Key Vault reference** in an app setting, `@Microsoft.KeyVault(SecretUri=...)`, with the app's managed identity holding **Key Vault Secrets User**. For the pull: the identity gets **AcrPull** and `acrUseManagedIdentityCreds` is on.
- Trap: the registry **admin user**, or an `ENV` line in the Dockerfile.

**3. Container Apps rollout and scale.** *"Send ten percent of traffic to the new version, and scale to zero when the Service Bus queue is empty."*
- Clue words: *ten percent of traffic*, *scale to zero*, *queue*.
- Answer: **multiple revision mode** with `--revision-weight`, plus a custom **KEDA** rule of type `azure-servicebus` with `messageCount` and min replicas 0. Use `--scale-rule-identity` to avoid a connection string.
- Trap: a **CPU or memory** rule, which can't scale to zero; or single revision mode, which sends all traffic to the latest revision.

**4. AKS image pulls.** *"After `kubectl apply`, the Pods show ImagePullBackOff. The image is in Azure Container Registry."*
- Clue words: *ImagePullBackOff*, *ACR*.
- Answer: read the **Events** in `kubectl describe pod`; check the image tag and that the kubelet identity has **AcrPull**, which `az aks update --attach-acr` grants.
- Trap: an `imagePullSecrets` entry with the admin password, or restarting Pods. For CrashLoopBackOff, `kubectl logs --previous` shows why the last container died.

## Azure Cosmos DB for NoSQL

**5. Cheap reads and sorting.** *"Fetch one order by its id as cheaply as possible. A report sorts by customer and date."*
- Clue words: *by its id*, *cheaply*, *sorts by two properties*.
- Answer: a **point read** with the id and the **partition key** (about 1 RU for a 1 KB item), and a **composite index** for `ORDER BY` on two properties. Session is the default consistency; clients can relax it, not strengthen it.
- Trap: a query `WHERE c.id = @id` without the partition key, which can fan out across partitions.

**6. Embeddings that follow the data.** *"Every new or updated product must get an embedding, and users search by meaning."*
- Clue words: *new or updated*, *search by meaning*.
- Answer: the **change feed** (processor or Functions trigger) with a **lease container**, and a container with a **vector policy** and vector index, queried with `TOP` and `ORDER BY VectorDistance(...)`.
- Trap: expecting the change feed to deliver **deletes** (latest-version mode doesn't), or changing a vector policy's dimensions after creation.

## PostgreSQL and Azure Managed Redis

**7. Vector search under memory pressure.** *"Millions of chunk embeddings, the server's memory can't hold the index, and results must stay inside one tenant."*
- Clue words: *millions*, *memory is the limit*, *one tenant*.
- Answer: a **DiskANN** index from `pg_diskann`; filter with `WHERE tenant_id = %s`, then `ORDER BY embedding <=> %s LIMIT k`. If the index can fit in memory, **HNSW** with a Memory Optimized tier is the alternative.
- Trap: **IVFFlat** built on an empty table (its lists come from existing data), or filtering in Python after the search.
- Related clues: Entra authentication puts a token in the **password** field; many short-lived clients point to the built-in **PgBouncer** on port 6432.

**8. Repeated questions to a model.** *"Users ask the same thing in different words, model calls are expensive, and cached prices must update when they change."*
- Clue words: *different words*, *cached*, *must update*.
- Answer: a **semantic cache** on a RediSearch vector index in Azure Managed Redis, plus **cache-aside** with a TTL (`SET ... EX`) and **deleting the key** when the price changes.
- Trap: an exact-match cache, which misses reworded questions, or a cache with no expiry.

## Try it

1. Pick two scenarios and write down only the clue words, without looking at the answers.
2. For each clue word, name the feature and the command or setting it points to.
3. Open the matching lesson notes and check your answers.
4. Nothing to clean up.

## Exam tips

- "Base image patched" means a base image update trigger; "never overwritten" means a locked tag or a digest.
- "Ten percent of traffic" needs multiple revision mode; "scale to zero" rules out CPU and memory rules.
- The cheapest Cosmos DB read is a point read with id and partition key.
- Memory is the limit for a large vector index: DiskANN; it fits: HNSW.
- Reworded questions need a semantic cache, not an exact-match cache.

## Key terms

- **Clue words**: the phrases in a scenario that point to one feature.
- **Trap**: a plausible answer with the right product and the wrong feature.
- **Point read**: a read by id and partition key, without a query.
