# Lab: Turn on S3 versioning and a lifecycle rule, and restore a deleted object

## Goal

You see how versioning protects you from overwrites and deletes. You upload a file twice, delete it, bring it back by removing its delete marker, and add a lifecycle rule that moves current data to a cheaper storage class and clears out old versions. Then you compare the console with what the API returns.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell in your browser.
- **Time:** about 25 minutes.
- **Cost:** almost nothing. A few small files cost a fraction of a cent, and you delete the bucket at the end.

## Before you start

Sign in as your admin user in your home Region. Create a file called `notes.txt` on your computer with one line: `version 1`.

## Step 1: Create a versioned bucket

1. Open **S3 > Buckets > Create bucket**.
2. **Bucket type:** General purpose. **Bucket name:** a unique lowercase name, for example `versions-lab-asha-20261224`.
3. **Object Ownership:** ACLs disabled (recommended).
4. **Block Public Access settings for this bucket:** keep **Block all public access** ticked.
5. **Bucket Versioning:** Enable.
6. **Default encryption:** **Encryption type:** Server-side encryption with Amazon S3 managed keys (SSE-S3).
7. Choose **Create bucket**.

## Step 2: Upload two versions of the same file

1. Open the bucket, choose **Upload > Add files**, pick `notes.txt`, choose **Upload**, then **Close**.
2. On your computer change the line in `notes.txt` to `version 2` and save.
3. Upload `notes.txt` again the same way. S3 keeps both.
4. Choose `notes.txt` in the object list and open the **Versions** tab. You see two versions, each with its own **Version ID**. The newer one is marked **(Current version)**.

## Step 3: Delete the file and restore it

1. Go back to the bucket's **Objects** tab with **Show versions** turned off. Tick `notes.txt`, choose **Delete**, type `delete` in the box and choose **Delete objects**, then **Close**.
2. `notes.txt` has gone from the list. Nothing was erased: S3 added a **delete marker**, which now acts as the current version.
3. Turn on **Show versions** (the toggle above the object list). You now see three rows for `notes.txt`: a **Delete marker** at the top and your two versions below it.
4. Tick only the row whose **Type** is **Delete marker**. Choose **Delete**, type `permanently delete` and choose **Delete objects**, then **Close**.
5. Turn off **Show versions**. `notes.txt` is back. Choose it, then **Open**: it contains `version 2`.

## Step 4: Add a lifecycle rule

1. Open the bucket's **Management** tab and, under **Lifecycle rules**, choose **Create lifecycle rule**.
2. **Lifecycle rule name:** `ia-30-noncurrent-60`.
3. **Choose a rule scope:** Apply to all objects in the bucket, and tick the acknowledgement box.
4. Under **Lifecycle rule actions** tick:
   - **Transition current versions of objects between storage classes**
   - **Permanently delete noncurrent versions of objects**
5. In **Transition current versions of objects between storage classes**: **Choose storage class transitions:** Standard-IA. **Days after object creation:** `30`. If the console shows a box acknowledging transition request costs, tick it.
6. In **Permanently delete noncurrent versions of objects**: **Days after objects become noncurrent:** `60`. Leave **Number of newer versions to retain** empty.
7. Review the timeline at the bottom of the page and choose **Create rule**.

S3 Standard-IA has a 30-day minimum storage charge, which is why 30 days is the earliest sensible transition. By default, lifecycle rules do not transition objects smaller than 128 KB, so your tiny `notes.txt` stays in S3 Standard; the rule still shows you the setup.

## Step 5: Compare with the API

Open **CloudShell** and run (with your bucket name):

```bash
aws s3api list-object-versions --bucket versions-lab-asha-20261224 --prefix notes.txt \
  --query '{Versions: Versions[].[VersionId,IsLatest,Size,LastModified], DeleteMarkers: DeleteMarkers}' --output json
```

You get two entries under `Versions`, each with a `VersionId` matching the console's **Versions** tab. The one with `IsLatest: true` is `version 2`. `DeleteMarkers` is `null` because you removed the marker. If you had not, it would list one marker with `IsLatest: true`, and the versions would all show `false`.

To see the full output, run the same command without `--query`. You can also read the lifecycle rule back:

```bash
aws s3api get-bucket-lifecycle-configuration --bucket versions-lab-asha-20261224
```

It shows a `Transitions` entry with `Days: 30` and `StorageClass: STANDARD_IA`, and `NoncurrentVersionExpiration` with `NoncurrentDays: 60`.

## Check your work

- **Properties > Bucket Versioning** shows Enabled.
- You restored `notes.txt` by deleting its delete marker, and it opens with `version 2`.
- **Management > Lifecycle rules** lists `ia-30-noncurrent-60` with a transition and a noncurrent version expiration.

## Clean up

1. Go to **Buckets**, select your bucket and choose **Empty**. Type `permanently delete` and choose **Empty**. This removes every version and delete marker.
2. Select the bucket again, choose **Delete**, type the bucket name and choose **Delete bucket**.

The next lab creates its own bucket, so you do not need to keep this one.
