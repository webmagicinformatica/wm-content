# KMS in depth: imported key material, external key stores, custom key stores and multi-Region keys

A bank's security policy says: "We generate our own keys, we can destroy them on demand, and our disaster recovery Region must decrypt the same data." A standard AWS KMS key doesn't meet all three. KMS has options for each: imported key material, custom key stores and multi-Region keys. The exam asks you to pick the right one and to know what you take on with it.

## Where the key material comes from

Every KMS key has an **origin**:

- `AWS_KMS`: KMS generates the key material in its own FIPS-validated HSMs. This is the default.
- `EXTERNAL`: you import your own key material (often called **bring your own key**, BYOK).
- `AWS_CLOUDHSM` or `EXTERNAL_KEY_STORE`: the key lives in a **custom key store**.

## Imported key material

The steps:

1. Create a KMS key with origin `EXTERNAL`. It has no key material yet and waits in the `PendingImport` state.
2. Call `GetParametersForImport` to get a **wrapping public key** and an **import token**. They are valid for 24 hours.
3. Encrypt (wrap) your key material with the public key, then call `ImportKeyMaterial`, optionally with an **expiration date**.

What changes for you:

| | AWS-generated | Imported |
|---|---|---|
| Who creates the material | KMS | You, in your own system |
| Durability | KMS's responsibility | Yours: keep a copy outside AWS |
| Expiry | Never | Optional expiry date; KMS deletes the material when it expires |
| Delete material now | No; only schedule key deletion (7 to 30 days) | Yes: `DeleteImportedKeyMaterial` makes the key unusable at once |
| Automatic rotation | Supported for symmetric keys | Not supported |

If imported material is deleted or expires, the key becomes unusable until you import the **same** material again, which you can only do if you kept a copy. That is the trade: you get the power to destroy keys instantly, and you take responsibility for never losing them.

**Rotating imported material:** automatic rotation is not available. The classic method is manual: create a new key, import new material, and repoint the alias. KMS has also added on-demand rotation for symmetric keys with imported material; check the current AWS KMS documentation for how it works today.

## Custom key stores

A custom key store keeps the key material outside the standard KMS HSMs, while your applications and AWS services still call the normal KMS API.

- **AWS CloudHSM key store**: KMS keys whose material is generated and stored in an AWS CloudHSM cluster that you own and manage, in your VPC. The cluster needs at least two active HSMs in different Availability Zones. Use it when you need keys in single-tenant HSMs that you control.
- **External key store (XKS)**: the key material stays in a key manager **outside AWS**, for example in your own data centre. KMS reaches it through an **XKS proxy** that you run. Use it only when a regulation requires keys to stay outside AWS: you own the availability, latency and durability of every request, and if the external key is unreachable, the data can't be decrypted.

Both support symmetric encryption keys only, and neither supports automatic rotation or imported key material. Both cost more to run and take more effort than a standard key.

## Multi-Region keys

A **multi-Region key** is a set of KMS keys in different Regions that share the **same key ID and key material**. The key ID starts with `mrk-`.

- You create a **primary** key in one Region and **replicate** it to others.
- Data encrypted in one Region can be decrypted in another without calling KMS across Regions or re-encrypting.
- Each replica is its own resource, with its own key policy, grants, aliases and enabled state. Rotation is managed on the primary and shared with the replicas.
- You can't convert an existing single-Region key into a multi-Region key.

Use them for disaster recovery, global applications and client-side encryption of data copied between Regions. Don't use them by default: a single-Region key keeps data tied to one Region, which is often what a data residency rule wants.

## Using a key from another account

Cross-account use needs both sides:

1. The **key policy** in the owning account allows the other account (or a specific role in it).
2. An **IAM policy** in the other account allows its principal to use the key, naming the key's full ARN (aliases don't work across accounts).

AWS managed keys can't be used this way; use a customer managed key.

## Worked example

| Requirement | Choice |
|---|---|
| "We create our own keys and must be able to destroy them instantly" | Imported key material, with a copy kept in your own escrow |
| "Key material must never be stored in AWS" | External key store (XKS) |
| "Keys in single-tenant HSMs we control, still used by S3 and EBS" | CloudHSM key store |
| "The DR Region must decrypt backups copied from us-east-1" | Multi-Region key with a replica in the DR Region |

## Try it

This creates one KMS key (a monthly charge, prorated, plus requests; check the AWS KMS pricing page). In AWS CloudShell, us-east-1:

1. Create a key for imported material and get the import parameters:
```bash
KEY_ID=$(aws kms create-key --origin EXTERNAL --query KeyMetadata.KeyId --output text)
aws kms get-parameters-for-import --key-id "$KEY_ID" \
  --wrapping-algorithm RSAES_OAEP_SHA_256 --wrapping-key-spec RSA_4096 > params.json
jq -r .PublicKey params.json | base64 -d > wrap.der
jq -r .ImportToken params.json | base64 -d > token.bin
```
2. Make 256 bits of key material and wrap it:
```bash
openssl rand -out material.bin 32
openssl pkeyutl -encrypt -in material.bin -out material.enc -inkey wrap.der -keyform DER \
  -pubin -pkeyopt rsa_padding_mode:oaep -pkeyopt rsa_oaep_md:sha256
```
3. Import it and check the key state is `Enabled`:
```bash
aws kms import-key-material --key-id "$KEY_ID" --encrypted-key-material fileb://material.enc \
  --import-token fileb://token.bin --expiration-model KEY_MATERIAL_DOES_NOT_EXPIRE
aws kms describe-key --key-id "$KEY_ID" --query KeyMetadata.KeyState
```
4. Run `aws kms delete-imported-key-material --key-id "$KEY_ID"` and describe the key again: it is `PendingImport`, unusable at once.
5. Clean up: `aws kms schedule-key-deletion --key-id "$KEY_ID" --pending-window-in-days 7` and `rm params.json wrap.der token.bin material.bin material.enc`.

## Exam tips

- "Delete key material immediately" or "set an expiry on key material" means imported key material; AWS-generated material can only be scheduled for deletion.
- With imported material, durability is your job: keep a copy, or the data is lost when the material expires or is deleted.
- "Keys must stay outside AWS" means an external key store, not CloudHSM (CloudHSM is still in AWS).
- Multi-Region keys share key material and ID, but each replica has its own key policy.
- Cross-account KMS use needs the key policy and the caller's IAM policy, with the key ARN.

## Key terms

- **Key origin**: where key material comes from (`AWS_KMS`, `EXTERNAL`, `AWS_CLOUDHSM`, `EXTERNAL_KEY_STORE`).
- **Import token**: the token that ties wrapped key material to one KMS key.
- **XKS proxy**: the component you run that connects KMS to an external key manager.
- **Multi-Region key**: related keys in several Regions with the same material and `mrk-` key ID.
