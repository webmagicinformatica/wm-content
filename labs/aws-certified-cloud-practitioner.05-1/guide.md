# Lab: Give a user least-privilege access with a group and a policy

**Goal:** set a password policy, give a new user read-only access through a group, write a narrow custom policy, and prove that the user can look but not create.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 25 minutes. IAM is free.

**Before you start:** sign in as your admin identity from the first lab. You'll need a private (incognito) browser window for step 6.

## 1. Set a password policy

1. Open **IAM** and choose **Account settings** in the left menu.
2. Under **Password policy**, choose **Edit**, then **Custom**.
3. Set:
   - **Password minimum length**: `14`
   - Tick **Require at least one number**
   - Tick **Require at least one non-alphanumeric character**
   - Tick **Prevent password reuse** and set `5`
4. Choose **Save changes**.

## 2. Create a read-only group

1. Choose **User groups**, then **Create group**.
2. Group name: `clf-lab-readers`.
3. Under **Attach permissions policies**, search for `ReadOnlyAccess` and tick the AWS managed policy with exactly that name.
4. Choose **Create user group**.
5. Choose **Policies**, open `ReadOnlyAccess`, and open the **JSON** view. The `Action` list is long and uses verbs such as `Describe*`, `Get*` and `List*`: actions that read, never create or delete.

## 3. Write a narrow custom policy

1. Choose **Policies**, then **Create policy**.
2. In the **Visual** editor, choose service **S3**.
3. Under **Actions allowed**, expand **List** and tick **ListBucket**; expand **Read** and tick **GetObject**.
4. Under **Resources**, choose **Specific**. For **bucket**, choose **Add ARNs** and type the bucket name `clf-lab-example-bucket`. For **object**, add the same bucket name and tick **Any object name**.
5. Choose **JSON** to see the result. It should contain these actions and resources, possibly combined in one statement with a `Sid` such as `VisualEditor0` (layout may differ):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:ListBucket"],
      "Resource": "arn:aws:s3:::clf-lab-example-bucket"
    },
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": "arn:aws:s3:::clf-lab-example-bucket/*"
    }
  ]
}
```

6. Choose **Next**, name it `clf-lab-s3-one-bucket`, and choose **Create policy**.

The bucket doesn't need to exist: this step is about reading what a least-privilege policy looks like. You won't attach it.

## 4. Create the user

1. Choose **Users**, then **Create user**.
2. User name: `clf-lab-alice`. Tick **Provide user access to the AWS Management Console**, choose **I want to create an IAM user**, choose **Custom password**, type a password that meets your new policy, and keep **Users must create a new password at next sign-in** ticked. Choose **Next**.
3. Choose **Add user to group**, tick `clf-lab-readers`, choose **Next**, then **Create user**.
4. Copy the **Console sign-in URL** and the password.

## 5. Check the user's credentials

1. Open `clf-lab-alice` and the **Security credentials** tab.
2. Under **Access keys**, note there are none: she can't use the CLI or SDKs, only the console. That's least privilege too.
3. If you have a spare authenticator, choose **Assign MFA device** and add it.

## 6. Test as the new user

1. Open a private browser window and go to the console sign-in URL.
2. Sign in as `clf-lab-alice` and set a new password when asked.
3. Open **Amazon EC2** or **IAM** and see that lists load: she can read.
4. Open **Amazon S3** and choose **Create bucket**. Enter any unique name and choose **Create bucket**.
5. Read the error: it says access is denied for `s3:CreateBucket`. Read-only means read-only.
6. Sign out and close the private window.

## Check your work

- **Account settings** shows the password policy: length 14, a number, a symbol, and no reuse of the last 5.
- `clf-lab-alice` could view resources but got access denied when creating a bucket.
- The JSON of `clf-lab-s3-one-bucket` allows only `s3:ListBucket` and `s3:GetObject` on one bucket.

## Clean up

1. **Users**: select `clf-lab-alice`, choose **Delete**, and confirm.
2. **User groups**: select `clf-lab-readers`, choose **Delete**, and confirm.
3. **Policies**: filter by **Customer managed**, select `clf-lab-s3-one-bucket`, choose **Delete**, and confirm.

Keep the password policy if you like; it's good practice.
