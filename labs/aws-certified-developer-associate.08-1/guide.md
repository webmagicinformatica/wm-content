# Lab: Envelope-encrypt a file with KMS and read a secret from Secrets Manager

**Goal:** use a customer managed AWS KMS key directly and through envelope encryption, see what an encryption context does, read a secret from AWS Secrets Manager in Python, and store an S3 object encrypted with your own key.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell (us-east-1). About 25 minutes. A customer managed KMS key is billed per month, pro rata, until it is deleted; with the 7-day waiting period that is cents. A secret is billed per month, pro rata, plus API calls. Check the current AWS KMS and Secrets Manager pricing pages.

**Before you start:** sign in as your admin identity, set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Make a folder and install the `cryptography` library for your user (CloudShell keeps it in your home directory):

```bash
mkdir -p ~/dva-kms && cd ~/dva-kms
python3 -m pip install --user --quiet cryptography
python3 -c "import cryptography; print(cryptography.__version__)"
```

The last line prints a version number.

## 1. Create the KMS key

1. Open **Key Management Service (KMS) > Customer managed keys > Create key**.
2. Key type: **Symmetric**. Key usage: **Encrypt and decrypt**. Choose **Next**.
3. Alias: `dva-lab`. Description: `DVA lab key`. Choose **Next**.
4. Key administrators: select the IAM user or role you are signed in as. Choose **Next**.
5. Key users: select the same identity. Choose **Next**, review the key policy and choose **Finish**.

CLI fallback (the default key policy lets IAM policies in your account control access, so your admin identity can use it):

```bash
KEY_ID=$(aws kms create-key --description "DVA lab key" --query KeyMetadata.KeyId --output text)
aws kms create-alias --alias-name alias/dva-lab --target-key-id "$KEY_ID"
```

## 2. Encrypt and decrypt with an encryption context

```bash
echo -n "order 1001: card ending 4242" > note.txt
aws kms encrypt --key-id alias/dva-lab --plaintext fileb://note.txt \
  --encryption-context app=dva --query CiphertextBlob --output text | base64 -d > note.enc
aws kms decrypt --ciphertext-blob fileb://note.enc --encryption-context app=dva \
  --query Plaintext --output text | base64 -d; echo
```

Expected: the original sentence. The CLI returns binary values as base64, so `base64 -d` turns them back into bytes. You didn't pass a key ID to `decrypt`: for symmetric keys the ciphertext records which key made it.

Now decrypt without the context:

```bash
aws kms decrypt --ciphertext-blob fileb://note.enc --query Plaintext --output text
```

Expected: `An error occurred (InvalidCiphertextException) when calling the Decrypt operation`. The encryption context is bound to the ciphertext as additional authenticated data. It isn't secret, and it appears in CloudTrail, but it must match exactly.

## 3. Envelope-encrypt a file with a data key

KMS `Encrypt` accepts at most 4 KB of data. For files you ask KMS for a data key, encrypt locally with it, and keep only the encrypted copy of the key.

```bash
head -c 200000 /dev/urandom | base64 > report.txt
cat > envelope_encrypt.py <<'EOF'
import os

import boto3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

kms = boto3.client("kms", region_name="us-east-1")
resp = kms.generate_data_key(KeyId="alias/dva-lab", KeySpec="AES_256",
                             EncryptionContext={"app": "dva"})
data_key = resp["Plaintext"]

nonce = os.urandom(12)
with open("report.txt", "rb") as f:
    data = f.read()
with open("report.txt.enc", "wb") as f:
    f.write(nonce + AESGCM(data_key).encrypt(nonce, data, None))
with open("report.txt.key", "wb") as f:
    f.write(resp["CiphertextBlob"])

del data_key, resp  # keep the plaintext key only as long as you need it
print(f"Encrypted {len(data)} bytes into report.txt.enc; encrypted data key in report.txt.key")
EOF
python3 envelope_encrypt.py
ls -l report.txt*
```

Expected: a line saying about 270,000 bytes were encrypted, and three files. `report.txt.key` is under 200 bytes: the data key wrapped by your KMS key. In Python, `del` removes the reference so the key can be garbage-collected; it does not guarantee the memory is wiped, which is one reason to use the AWS Encryption SDK in production code.

## 4. Decrypt the data key and recover the file

```bash
cat > envelope_decrypt.py <<'EOF'
import boto3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

kms = boto3.client("kms", region_name="us-east-1")
with open("report.txt.key", "rb") as f:
    data_key = kms.decrypt(CiphertextBlob=f.read(),
                           EncryptionContext={"app": "dva"})["Plaintext"]
with open("report.txt.enc", "rb") as f:
    blob = f.read()
plain = AESGCM(data_key).decrypt(blob[:12], blob[12:], None)
with open("report.decrypted.txt", "wb") as f:
    f.write(plain)
print("Recovered", len(plain), "bytes")
EOF
python3 envelope_decrypt.py
cmp report.txt report.decrypted.txt && echo "Files match"
```

Expected: `Recovered ... bytes` and `Files match`. Only the small data key went to KMS; the file never left CloudShell.

## 5. Store and read a secret

1. Open **Secrets Manager > Store a new secret**.
2. Secret type: **Other type of secret**. Under **Key/value pairs** add `username` = `dva_app` and `password` = `not-a-real-password-123`. Encryption key: `aws/secretsmanager`. Choose **Next**.
3. Secret name: `dva/db`. Choose **Next**. Leave rotation off and choose **Next**, then **Store**.

CLI fallback:

```bash
aws secretsmanager create-secret --name dva/db \
  --secret-string '{"username": "dva_app", "password": "not-a-real-password-123"}'
```

Read it from Python:

```bash
cat > read_secret.py <<'EOF'
import json

import boto3

sm = boto3.client("secretsmanager", region_name="us-east-1")
secret = json.loads(sm.get_secret_value(SecretId="dva/db")["SecretString"])
print("username:", secret["username"])
print("password length:", len(secret["password"]))
EOF
python3 read_secret.py
```

Expected: `username: dva_app` and `password length: 23`. Print a length, never the password, so it doesn't land in logs.

## 6. Upload with SSE-KMS and check the object

Replace `xy` with your initials:

```bash
export BUCKET="dva-kms-xy-$(date +%s)"
aws s3 mb "s3://$BUCKET"
aws s3api put-object --bucket "$BUCKET" --key report.txt --body report.txt \
  --server-side-encryption aws:kms --ssekms-key-id alias/dva-lab
python3 - <<'EOF'
import os
import boto3
h = boto3.client("s3", region_name="us-east-1").head_object(Bucket=os.environ["BUCKET"], Key="report.txt")
print("ServerSideEncryption:", h["ServerSideEncryption"])
print("SSEKMSKeyId:", h["SSEKMSKeyId"])
EOF
aws kms describe-key --key-id alias/dva-lab --query KeyMetadata.Arn --output text
```

Expected: `ServerSideEncryption: aws:kms` and an `SSEKMSKeyId` equal to the key ARN printed by the last command. S3 resolved the alias to your key.

## Check your work

- `Files match` after envelope decryption, and decrypting `note.enc` without the context failed.
- `read_secret.py` printed the username from `dva/db`.
- `head_object` showed `aws:kms` with your key's ARN.

## Clean up

```bash
aws secretsmanager delete-secret --secret-id dva/db --force-delete-without-recovery
aws s3 rb "s3://$BUCKET" --force
KEY_ID=$(aws kms describe-key --key-id alias/dva-lab --query KeyMetadata.KeyId --output text)
aws kms delete-alias --alias-name alias/dva-lab
aws kms schedule-key-deletion --key-id "$KEY_ID" --pending-window-in-days 7
cd ~ && rm -rf ~/dva-kms
```

The last KMS command shows `KeyState: PendingDeletion` and a `DeletionDate` seven days ahead; the key cannot be used meanwhile, and you can cancel with `aws kms cancel-key-deletion` if you need it. Once the key is deleted, anything still encrypted under it can never be decrypted. The next lab doesn't need anything from this one.
