# Lab: Replicate an S3 bucket to another Region

**Goal:** set up **S3 Cross-Region Replication (CRR)** from a bucket in us-east-1 to a bucket in us-west-2. Replicate only one prefix, store the copies in a cheaper storage class, and watch the replication status of each object. Then see what replication does **not** copy: objects that existed before the rule, and permanent deletes of a version.

**Where and cost:** your own AWS account, in AWS CloudShell and the S3 console, Regions us-east-1 and us-west-2. About 25 minutes. A few tiny objects, their replication requests and a few KB of cross-Region data transfer cost a fraction of a cent on your credits. The replicas use S3 Standard-IA, which bills each object as at least 128 KB for at least 30 days: still a tiny fraction of a cent for this lab. Delete both buckets at the end.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell** from the top bar. Use one CloudShell tab for the whole lab.

## Part 1: Two versioned buckets in two Regions

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
SRC=saa-lab-crr-src-$ACCOUNT_ID
DST=saa-lab-crr-dst-$ACCOUNT_ID
aws s3api create-bucket --bucket $SRC --query Location --output text
aws s3api create-bucket --bucket $DST --region us-west-2 \
  --create-bucket-configuration LocationConstraint=us-west-2 --query Location --output text
for b in $SRC $DST; do aws s3api put-bucket-versioning --bucket $b --versioning-configuration Status=Enabled; done
echo "before replication" > old.txt
aws s3 cp old.txt s3://$SRC/docs/old.txt
```

Replication needs **versioning on both buckets**. `old.txt` is uploaded **before** replication exists, on purpose.

## Part 2: A role for S3 to replicate with

```bash
cat > s3-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "s3.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
cat > crr-policy.json <<EOF
{"Version": "2012-10-17", "Statement": [
  {"Effect": "Allow", "Action": ["s3:GetReplicationConfiguration", "s3:ListBucket"], "Resource": "arn:aws:s3:::$SRC"},
  {"Effect": "Allow", "Action": ["s3:GetObjectVersionForReplication", "s3:GetObjectVersionAcl", "s3:GetObjectVersionTagging"],
   "Resource": "arn:aws:s3:::$SRC/*"},
  {"Effect": "Allow", "Action": ["s3:ReplicateObject", "s3:ReplicateDelete", "s3:ReplicateTags"], "Resource": "arn:aws:s3:::$DST/*"}
]}
EOF
ROLE_ARN=$(aws iam create-role --role-name saa-lab-crr --assume-role-policy-document file://s3-trust.json \
  --query Role.Arn --output text)
aws iam put-role-policy --role-name saa-lab-crr --policy-name replicate --policy-document file://crr-policy.json
```

The role may read object versions from the source and write replicas to the destination, nothing more.

## Part 3: The replication rule

```bash
cat > replication.json <<EOF
{"Role": "$ROLE_ARN",
 "Rules": [{
   "ID": "docs-to-oregon",
   "Priority": 1,
   "Status": "Enabled",
   "Filter": {"Prefix": "docs/"},
   "DeleteMarkerReplication": {"Status": "Enabled"},
   "Destination": {"Bucket": "arn:aws:s3:::$DST", "StorageClass": "STANDARD_IA"}
 }]}
EOF
sleep 10
aws s3api put-bucket-replication --bucket $SRC --replication-configuration file://replication.json
```

The rule replicates objects under `docs/` and stores the replicas in **S3 Standard-IA**, a common choice for a disaster recovery copy. It also replicates **delete markers**, so that a normal delete in the source hides the object in the destination too.

## Part 4: Upload and watch the status

```bash
echo "quarterly report" > report.txt
aws s3 cp report.txt s3://$SRC/docs/report.txt
aws s3 cp report.txt s3://$SRC/tmp/report.txt
aws s3api head-object --bucket $SRC --key docs/report.txt --query ReplicationStatus --output text
sleep 30
aws s3api head-object --bucket $SRC --key docs/report.txt --query ReplicationStatus --output text
aws s3api head-object --bucket $DST --key docs/report.txt --region us-west-2 --query '[ReplicationStatus, StorageClass]' --output text
aws s3 ls s3://$DST --recursive --region us-west-2
```

Output:

- `PENDING` (or already `COMPLETED`), then `COMPLETED` on the source object.
- `REPLICA  STANDARD_IA` on the destination copy.
- The destination lists **only** `docs/report.txt`.

`tmp/report.txt` is outside the prefix, and `docs/old.txt` was there **before** the rule. Replication only copies new objects. To copy existing ones, you run **S3 Batch Replication**, a batch job with its own small charges. Most objects replicate within seconds to minutes; **S3 Replication Time Control (RTC)** adds an SLA of 99.99% within 15 minutes, for an extra charge.

## Part 5: What happens to deletes

```bash
aws s3 rm s3://$SRC/docs/report.txt
sleep 20
aws s3 ls s3://$DST/docs/ --region us-west-2
aws s3api list-object-versions --bucket $DST --prefix docs/report.txt --region us-west-2 \
  --query '{versions: length(Versions || `[]`), deleteMarkers: length(DeleteMarkers || `[]`)}'
```

The `ls` shows nothing: the **delete marker** was replicated, so the object looks deleted in Oregon too. But `list-object-versions` shows `versions: 1, deleteMarkers: 1`: the data is still there, under the marker.

Now delete a **specific version** in the source (a permanent delete):

```bash
VID=$(aws s3api list-object-versions --bucket $SRC --prefix docs/report.txt --query 'Versions[0].VersionId' --output text)
aws s3api delete-object --bucket $SRC --key docs/report.txt --version-id $VID --query VersionId --output text
sleep 20
aws s3api list-object-versions --bucket $DST --prefix docs/report.txt --region us-west-2 --query 'length(Versions || `[]`)'
```

The destination still has `1` version. S3 **never replicates deletes of a specific version**, so a mistake or a malicious delete in the source can't destroy the replica. That makes CRR useful for protection, together with **S3 Object Lock** if you need copies that can't be deleted at all.

In the S3 console, open `saa-lab-crr-src-...`, **Management**, **Replication rules**: you see `docs-to-oregon` with its scope, destination, storage class and role.

## Check your work

- `docs/report.txt` went from `PENDING` to `COMPLETED`, and its replica says `REPLICA` and `STANDARD_IA`.
- `tmp/report.txt` and `docs/old.txt` were not replicated.
- The delete marker was replicated, but the permanent delete of a version was not.

## Clean up

```bash
python3 - "$SRC" "$DST" <<'EOF'
import sys
import boto3

for name, region in [(sys.argv[1], "us-east-1"), (sys.argv[2], "us-west-2")]:
    bucket = boto3.resource("s3", region_name=region).Bucket(name)
    bucket.object_versions.delete()  # every version and delete marker
    bucket.delete()
    print("deleted", name)
EOF
aws iam delete-role-policy --role-name saa-lab-crr --policy-name replicate
aws iam delete-role --role-name saa-lab-crr
rm -f old.txt report.txt s3-trust.json crr-policy.json replication.json
```

A versioned bucket can only be deleted once every version and delete marker is gone; the script deletes them all, then the bucket. The source bucket is deleted first, so nothing new replicates while you empty the destination.

## Troubleshooting

- **`put-bucket-replication` fails with `InvalidRequest` about versioning**: versioning must be enabled on both buckets; run the `put-bucket-versioning` loop again.
- **The status stays `PENDING` or becomes `FAILED`**: check the role policy names both buckets exactly (`aws iam get-role-policy --role-name saa-lab-crr --policy-name replicate`). A role created seconds earlier can also cause a first `FAILED`; upload the file again.
- **`BucketNotEmpty` from the clean-up script**: a replica arrived after the listing; run the script again.
