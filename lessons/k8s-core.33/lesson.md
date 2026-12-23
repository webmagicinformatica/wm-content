# Extending Kubernetes: CustomResourceDefinitions and operators

Running a database well takes more than a StatefulSet. Someone has to set up replication, take backups, promote a replica when the primary fails, and upgrade it without losing data. That knowledge usually lives in a runbook and in the heads of a few people. What if you could write `kind: Database`, say "three replicas, 20 GiB", and have software inside the cluster do the rest? That is what **CustomResourceDefinitions** and **operators** give you.

Think of an office. A CRD adds a **new form** to the office; an operator is the **specialist clerk** who knows how to process it.

## CustomResourceDefinitions

A **CustomResourceDefinition** (CRD) adds a new kind to the Kubernetes API. Once it is installed, the API server stores, validates and serves the new kind like any built-in one: kubectl, RBAC, `kubectl explain` and watches all work.

```yaml
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: databases.example.com
spec:
  group: example.com
  scope: Namespaced
  names:
    kind: Database
    plural: databases
    singular: database
    shortNames: [db]
  versions:
  - name: v1
    served: true
    storage: true
    subresources:
      status: {}
    schema:
      openAPIV3Schema:
        type: object
        properties:
          spec:
            type: object
            required: [engine, storage]
            properties:
              engine:
                type: string
                enum: [postgres, mysql]
              replicas:
                type: integer
                minimum: 1
                default: 1
              storage:
                type: string
            x-kubernetes-validations:
            - rule: "self.engine == 'postgres' || self.replicas == 1"
              message: "only postgres databases can have more than one replica"
```

- The name is `<plural>.<group>`.
- Each **version** has an **OpenAPI v3 schema**: field types, required fields, enums, minimums and defaults. The API server rejects objects that don't match.
- **CEL validation rules** (`x-kubernetes-validations`) check things a schema can't, such as one field depending on another. CEL is the Common Expression Language.
- The **status subresource** keeps `status` separate, so users write the spec and the controller writes the status.

A custom resource then looks like any other object:

```yaml
apiVersion: example.com/v1
kind: Database
metadata:
  name: orders
spec:
  engine: postgres
  replicas: 3
  storage: 20Gi
```

Try `engine: mysql` with three replicas and the API server refuses it with the rule's message.

## A custom resource on its own is just data

Applying the `Database` above stores a record, and nothing else happens. No Pods, no disks. Something has to **watch** these objects and act on them: a **controller**. That is the same reconcile loop the built-in controllers run: **observe** the desired state, **compare** it with what exists, **act** to close the gap, and repeat.

## Operators

An **operator** is a controller plus one or more CRDs that carry the **operational knowledge** for one piece of software: how to install it, configure it, upgrade it, back it up and fail it over. A database operator reads a short custom resource and creates the StatefulSet, Services, Secrets, backup jobs and monitoring for you, then keeps them right.

Well-known examples:

- **CloudNativePG** runs PostgreSQL clusters. A minimal cluster:

```yaml
apiVersion: postgresql.cnpg.io/v1
kind: Cluster
metadata:
  name: orders-db
spec:
  instances: 3
  storage:
    size: 20Gi
```

- **cert-manager** issues and renews TLS certificates from `Certificate` resources.
- The **Prometheus Operator** runs Prometheus and adds `ServiceMonitor` resources.

Operators are usually built with frameworks such as **Kubebuilder** or the **Operator Framework**.

## You already use CRDs

Gateway API is a set of CRDs: `GatewayClass`, `Gateway` and `HTTPRoute` are installed separately from Kubernetes itself. To see what is installed:

```bash
kubectl get crds
kubectl api-resources --api-group=gateway.networking.k8s.io
kubectl explain httproute.spec
```

## Judging an operator

An operator gets wide permissions and makes decisions for you, so choose carefully:

- **Maturity**: is it widely used, with stable API versions?
- **Maintainers**: who maintains it, and how active are releases and security fixes?
- **Upgrade path**: how are the operator and its CRDs upgraded, and are old versions converted?
- **What it can delete**: does deleting the custom resource delete the data and its volumes?
- **Permissions**: what RBAC rights does it ask for, in which namespaces?

If no mature operator exists, a managed service may be the better choice.

## Other extension points

| Extension | What it does |
|---|---|
| Admission webhooks | Your HTTP service validates or changes objects before they are stored |
| ValidatingAdmissionPolicy | Validation rules written in CEL, run inside the API server, no webhook needed |
| MutatingAdmissionPolicy | Changes to objects written in CEL; stable since v1.36 |
| API aggregation | A separate API server behind the main one, as metrics-server serves the Metrics API |

## Also worth knowing

An operator for a database typically creates the StatefulSet, Services for reads and writes, and the Secrets that hold passwords.

## Try it

You need a practice cluster and kubectl.

1. Save the CRD above as `crd.yaml` and apply it: `kubectl apply -f crd.yaml`.
2. Run `kubectl api-resources --api-group=example.com` and `kubectl explain database.spec`.
3. Save the `orders` Database as `db.yaml`, apply it, and list it with `kubectl get db`. Notice that no Pods appear: there is no controller.
4. Change `engine` to `mysql`, apply again, and read the validation error.
5. Clean up: `kubectl delete -f crd.yaml`. Deleting a CRD also deletes every custom resource of that kind.

## Common mistakes

- Expecting a custom resource to do something when no controller is installed.
- Deleting a CRD to "tidy up" and losing every object of that kind.
- Installing an operator with cluster-wide rights without reading what it can delete.
- Writing your own operator when a mature one or a managed service already exists.

## Key terms

- **CustomResourceDefinition (CRD)**: adds a new kind, with a schema, to the API.
- **Custom resource**: an object of a kind defined by a CRD.
- **Controller**: a loop that watches objects and acts to match their desired state.
- **Operator**: a controller with operational knowledge for one piece of software.
- **CEL**: the Common Expression Language, used for validation rules and admission policies.
