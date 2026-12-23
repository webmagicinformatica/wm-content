# Investigating with audit logs: who did what, and when

An alert says a Secret holding database credentials was read in the middle of the night. The audit log on the control-plane node has hundreds of thousands of lines. Somewhere in there is the one event that tells you which identity read it, from which address and at what time. Finding it is a matter of knowing the fields and asking the right `jq` question.

## The fields that answer the questions

Each line of the audit log is one JSON event. The fields you will use most:

| Question | Field |
|---|---|
| Who? | `user.username`, `user.groups` |
| Did what? | `verb` (`get`, `list`, `create`, `delete`, `patch`...) |
| To which object? | `objectRef.resource`, `objectRef.namespace`, `objectRef.name`, `objectRef.subresource` |
| Did it work? | `responseStatus.code` (200, 201, 403...) |
| From where? | `sourceIPs` |
| When? | `requestReceivedTimestamp` |
| With what tool? | `userAgent` |

A service account appears as `system:serviceaccount:<namespace>:<name>`. Anonymous requests appear as `system:anonymous`.

## Filtering with jq

`jq` reads one JSON object per line and keeps the ones a `select` matches. Use `-c` for one compact line per result.

```bash
LOG=/var/log/kubernetes/audit/audit.log

# every read of Secrets
jq -c 'select(.objectRef.resource=="secrets" and (.verb=="get" or .verb=="list"))' $LOG

# everything one service account did
jq -c 'select(.user.username=="system:serviceaccount:shop:api")' $LOG

# refused requests: someone trying what they are not allowed to do
jq -c 'select(.responseStatus.code==403)' $LOG

# exec into pods
jq -c 'select(.objectRef.subresource=="exec")' $LOG
```

Print just the fields you need with an object at the end of the filter:

```bash
jq -c 'select(.objectRef.resource=="secrets")
  | {t: .requestReceivedTimestamp, who: .user.username, verb, ns: .objectRef.namespace,
     name: .objectRef.name, ip: .sourceIPs[0], code: .responseStatus.code}' $LOG
```

## A worked example: who read the database Secret?

```bash
jq -c 'select(.objectRef.resource=="secrets" and .objectRef.name=="db-credentials" and .verb=="get")
  | {t: .requestReceivedTimestamp, who: .user.username, ip: .sourceIPs[0], code: .responseStatus.code}' $LOG
```

The result narrows to a few lines. One stands out, for example:

```json
{"t":"2026-11-30T02:14:07.512Z","who":"system:serviceaccount:shop:api","ip":"10.0.1.23","code":200}
```

A service account read the Secret at 02:14 from a pod address, and it worked. Next questions: should that account read Secrets at all, and what else did it do? Run the service account filter above for the same time window, and check its permissions:

```bash
kubectl auth can-i --list --as=system:serviceaccount:shop:api -n shop
kubectl get rolebindings,clusterrolebindings -A -o wide | grep 'shop/api'
```

If the account can read every Secret in the namespace, the investigation has also found the weakness to fix.

## Signs of an attack

- An application's service account calling `list` on `secrets`, or anything outside its normal work.
- `create` on `pods/exec`, especially by unexpected users or at odd hours.
- New `clusterrolebindings` or `rolebindings`, especially to `cluster-admin`.
- Requests from `system:anonymous`.
- Many `403` responses in a row: someone probing what they can do.
- A `userAgent` that does not fit, such as `curl` for an identity that normally uses an operator or `kubectl`. Remember that the client sets this field, so it can be faked: use it as a hint, never as proof.

## Keeping logs useful

An attacker with root on the control-plane node can edit a local log. Send audit events off the node (the webhook backend or a log shipper) to storage they cannot change, and keep them long enough to investigate incidents found weeks later. The rotation flags only keep a limited number of local files.

## Audit logs versus other logs

- **Audit logs**: every API request: who changed or read which object.
- **Container logs** (`kubectl logs`): what the application printed.
- **Node logs** (`journalctl -u kubelet`, syslog): what the kubelet, runtime and operating system did.

An `exec` shows up in the audit log, but the commands typed inside the shell do not. For those you need runtime tools such as Falco.

## Try it

1. On a test cluster with audit logging on, run `kubectl create serviceaccount test-sa`, then try to list Secrets with only a token for it. Don't use `kubectl --token` on the control plane node: kubectl still sends the admin's client certificate from your kubeconfig, and that wins. Use curl instead: `curl -sk -H "Authorization: Bearer $(kubectl create token test-sa)" $(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')/api/v1/namespaces/default/secrets`. It is refused with 403, which is what you want to find.
2. Find the event with `jq` and print the time, user, verb and response code.
3. Find all `403` responses from that account.
4. Clean up: delete the service account and any Secret you created.

## Exam tips

- Start with the object: filter by `objectRef.resource` and `objectRef.name`, then read `user.username`.
- Service accounts look like `system:serviceaccount:<ns>:<name>`; write the full name in answers.
- Write answers in the exact format the task asks for, often to a file.
- `grep` works for a quick first pass; `jq` gives precise answers.

## Key terms

- **objectRef**: the part of an audit event that names the resource, namespace, name and subresource.
- **sourceIPs**: the client addresses the request came from.
- **jq**: a command-line JSON processor.
- **userAgent**: the client software that sent the request.
