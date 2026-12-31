# Lab: Extend the API with a CustomResourceDefinition and check API versions

**Goal:** add a new kind, `Website`, to the Kubernetes API with a CustomResourceDefinition (CRD), let the API server validate it with a schema, use kubectl on it like a built-in kind, and see how API groups and versions are listed so you can spot deprecated ones before an upgrade.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`. No cost beyond Codespace time. About 15 minutes.

## Before you start

Continue in the `kcna-lab` folder; the cluster is running and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Watch the lessons "Extending Kubernetes: CustomResourceDefinitions and operators" and "Upgrades and deprecated APIs" first.

## 1. Define a new kind

1. Write the CRD. It adds the kind `Website` in the group `kcna.example.com`, with a schema that requires a URL and allows 1 to 5 replicas, and two extra columns for `kubectl get`:

   ```bash
   cat > website-crd.yaml <<'YAML'
   apiVersion: apiextensions.k8s.io/v1
   kind: CustomResourceDefinition
   metadata:
     name: websites.kcna.example.com
   spec:
     group: kcna.example.com
     scope: Namespaced
     names:
       kind: Website
       plural: websites
       singular: website
       shortNames: ["ws"]
     versions:
       - name: v1
         served: true
         storage: true
         schema:
           openAPIV3Schema:
             type: object
             properties:
               spec:
                 type: object
                 required: ["url"]
                 properties:
                   url:
                     type: string
                     description: The address the site is served from.
                   replicas:
                     type: integer
                     minimum: 1
                     maximum: 5
                     default: 1
         additionalPrinterColumns:
           - name: URL
             type: string
             jsonPath: .spec.url
           - name: Replicas
             type: integer
             jsonPath: .spec.replicas
   YAML
   kubectl apply -f website-crd.yaml
   kubectl get crd websites.kcna.example.com
   ```

   The CRD is created. The name must be `<plural>.<group>`.
2. The API server now serves the new kind. Look it up like any other:

   ```bash
   sleep 10
   kubectl api-resources --api-group=kcna.example.com
   kubectl explain website.spec
   ```

   `api-resources` shows `websites`, short name `ws`, `NAMESPACED true`, kind `Website`. `explain` prints the two fields and the URL description from your schema.

## 2. Create custom resources

3. Create one valid and one invalid Website:

   ```bash
   cat > websites.yaml <<'YAML'
   apiVersion: kcna.example.com/v1
   kind: Website
   metadata:
     name: blog
   spec:
     url: https://blog.example.com
   YAML
   kubectl apply -f websites.yaml
   kubectl get ws
   kubectl apply -f - <<'YAML'
   apiVersion: kcna.example.com/v1
   kind: Website
   metadata:
     name: shop
   spec:
     url: https://shop.example.com
     replicas: 10
   YAML
   ```

   `kubectl get ws` shows `blog` with its URL and `1` replica: the schema filled in the default. The second apply is rejected with a message that `spec.replicas` should be less than or equal to 5. The API server validated it; no code of yours ran.
4. Notice what did not happen: no Pods, no Deployment. A CRD only stores data in etcd and serves it through the API. An **operator** is a controller you install next to a CRD: it watches these objects and reconciles the real world to match, for example creating a Deployment with `replicas` Pods for each Website. Argo CD's `Application` and Prometheus Operator's `ServiceMonitor`, which you meet later in the course, work this way.

## 3. API groups, versions and deprecations

5. List the groups and versions the cluster serves:

   ```bash
   kubectl api-versions | grep -E '^(apps|batch|autoscaling|policy|kcna.example.com)/'
   kubectl get --raw /apis/kcna.example.com/v1 | head -c 300; echo
   ```

   You see `apps/v1`, `autoscaling/v1` and `autoscaling/v2`, `batch/v1`, `policy/v1` and your `kcna.example.com/v1`. The second command calls the REST path kubectl uses behind the scenes.
6. Ask the API server whether anything has called an API that is deprecated:

   ```bash
   kubectl get --raw /metrics | grep apiserver_requested_deprecated_apis || echo "No deprecated API calls recorded"
   ```

   On a new cluster you may see `No deprecated API calls recorded`, or a line for the core `endpoints` resource (`version="v1"`): the old Endpoints API is deprecated in favour of EndpointSlices, and parts of the cluster still use it. If something did use a deprecated version, a line names its group, version, resource and the release that removes it. Before an upgrade, check this metric and the Kubernetes deprecation guide, and move manifests to the stable version. kubectl also prints a `Warning:` line when you use a deprecated API.

## Check your work

- `kubectl get ws` lists `blog` with `1` replica.
- The `shop` Website with 10 replicas was rejected by the schema.
- `kubectl api-versions` includes `kcna.example.com/v1`.

## Clean up

```bash
kubectl delete -f website-crd.yaml
kubectl get ws
```

Deleting the CRD also deletes every Website, and `kubectl get ws` now says the server doesn't have that resource type. Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **`metadata.name: Invalid value`.** The CRD name must be exactly `websites.kcna.example.com`, the plural and the group.
- **`no matches for kind "Website"`.** The CRD isn't established yet. Wait a few seconds or run `kubectl wait --for condition=established crd/websites.kcna.example.com`.
- **`kubectl get --raw /metrics` is forbidden.** You are not using the kind admin context. Run `kubectl config use-context kind-kcna`.
