# Lab: Store objects in Amazon S3 with versioning and a lifecycle rule

**Goal:** create a private S3 bucket, upload an object, keep earlier versions with versioning, recover a deleted object, and add a lifecycle rule that moves data to cheaper storage classes over time.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 20 minutes. A few small files cost a fraction of a cent.

**Before you start:** sign in as your admin identity. Create a text file called `notes.txt` on your computer containing one line, for example `first version`.

## 1. Create the bucket

1. Open **Amazon S3** and choose **Create bucket**.
2. **Bucket type**: **General purpose**. **AWS Region**: `us-east-1`.
3. **Bucket name**: `clf-lab-` followed by your initials and some random digits, for example `clf-lab-ak-48213`. Bucket names are global, so it must be unique across all AWS accounts.
4. **Object Ownership**: keep **ACLs disabled**.
5. **Block Public Access settings for this bucket**: keep **Block all public access** ticked.
6. **Bucket Versioning**: keep **Disable** for now.
7. **Default encryption**: keep **Server-side encryption with Amazon S3 managed keys (SSE-S3)**.
8. Choose **Create bucket**.

## 2. Upload an object and try its URL

1. Open the bucket, choose **Upload**, then **Add files**, pick `notes.txt`, and choose **Upload**. Choose **Close**.
2. Open `notes.txt` in the bucket's **Objects** list. Read:
   - **Storage class**: **Standard**
   - **Server-side encryption**: **SSE-S3**
   - **Object URL**
3. Copy the **Object URL** and open it in a private browser window.

You get an XML page saying **AccessDenied**. The object is private because Block Public Access is on and no policy allows public reads. That's the safe default. (The **Open** button in the console works because it uses a short-lived signed link for you.)

## 3. Turn on versioning

1. Open the bucket's **Properties** tab. Under **Bucket Versioning**, choose **Edit**, choose **Enable**, and choose **Save changes**.
2. On your computer, change `notes.txt` to say `second version`.
3. Upload it to the bucket again with the same name.
4. On the **Objects** tab, turn on **Show versions**.

`notes.txt` now has two versions, each with its own **Version ID**. The newer one is the current version.

## 4. Delete and recover

1. Turn off **Show versions**. Select `notes.txt` and choose **Delete**. Type `delete` and confirm.
2. The object disappears from the list.
3. Turn on **Show versions** again. You see a **Delete marker** on top of the two versions. Nothing was actually erased.
4. Select only the **Delete marker** and choose **Delete**. Type `permanently delete` and confirm.
5. Turn off **Show versions**: `notes.txt` is back, with the `second version` content.

With versioning, a delete adds a marker; removing the marker restores the object.

## 5. Add a lifecycle rule

1. Open the bucket's **Management** tab and choose **Create lifecycle rule**.
2. **Lifecycle rule name**: `clf-lab-tiering`.
3. **Choose a rule scope**: **Apply to all objects in the bucket**, and tick the acknowledgement.
4. Under **Lifecycle rule actions**, tick:
   - **Transition current versions of objects between storage classes**
   - **Permanently delete noncurrent versions of objects**
5. Transitions for current versions:
   - **Standard-IA**, **Days after object creation**: `30`
   - Choose **Add transition**: **Glacier Flexible Retrieval (formerly Glacier)**, **Days after object creation**: `90`
6. If a warning mentions transition costs for small objects, tick the acknowledgement. Small objects can cost more to transition than they save.
7. **Permanently delete noncurrent versions**: **Days after objects become noncurrent**: `30`.
8. Choose **Create rule**.

## 6. Read the summary and metrics

1. On the **Management** tab, open `clf-lab-tiering` and read the timeline: day 0 Standard, day 30 Standard-IA, day 90 Glacier Flexible Retrieval, and noncurrent versions deleted 30 days after they're replaced.
2. Open the **Metrics** tab and find **Total bucket size** and **Total number of objects**. These daily storage metrics can take up to a day to show new data.

## Check your work

- **Bucket Versioning** is **Enabled**, and `notes.txt` shows two versions.
- The object URL returns **AccessDenied** in a private window.
- The lifecycle rule lists both transitions (Standard-IA after 30 days, Glacier Flexible Retrieval after 90 days) and the noncurrent-version expiry.

## Clean up

1. Select the bucket in the bucket list and choose **Empty**. Type `permanently delete` and choose **Empty**. This removes every version and delete marker.
2. Select the bucket again, choose **Delete**, type the bucket name and choose **Delete bucket**.
