# Lab: Give read-only access the least-privilege way in AWS IAM

## Goal

Check that your root user is protected, then give a practice user read-only access through a group, sign in as that user and watch AWS refuse a change. You practise least privilege: permissions go to groups, and a user gets only what the job needs.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console in your browser.
- **Time:** about 20 minutes.
- **Cost:** nothing. AWS IAM has no charge.

## Before you start

Sign in to your AWS account. If you only have the root user, that is fine for this lab; afterwards, use an everyday identity rather than root for daily work.

## 1. Check the root user is protected

1. Search `IAM` and open **IAM**. The **Dashboard** shows **Security recommendations**.
2. Check that **Root user has MFA** shows a green tick. If not, open the account menu (top right) > **Security credentials** > **Assign MFA device** and add your authenticator app, as in the account set-up lab.
3. Check that the root user has **no access keys** (the same page, **Access keys** section). Root access keys are a serious risk; delete any you find.

## 2. Create a read-only group

4. In IAM, open **Access management > User groups** > **Create group**.
5. **User group name:** `auditors`.
6. Under **Attach permissions policies**, search `ReadOnlyAccess` and tick the AWS managed policy **ReadOnlyAccess** (not *ViewOnlyAccess* or any other).
7. Select **Create user group**.

The policy allows reading and listing most services, and no create, change or delete actions.

## 3. Create a practice user in the group

8. Open **Users** > **Create user**.
9. **User name:** `practice-auditor`. Tick **Provide user access to the AWS Management Console**.
10. If asked whether to use Identity Center or an IAM user, choose **I want to create an IAM user** (fine for a practice lab).
11. Choose **Custom password**, type a strong password, and keep **Users must create a new password at next sign-in** ticked. Select **Next**.
12. **Permissions options:** **Add user to group**, tick `auditors`. Select **Next**, then **Create user**.
13. On the last page, copy the **Console sign-in URL** (it contains your account ID or alias). Select **Return to users list**.

## 4. Sign in as the read-only user

14. Open a **private** (incognito) browser window and paste the console sign-in URL.
15. Sign in as `practice-auditor` with the password, and set a new password when asked.
16. Open **S3**: you can see the list of buckets (it may be empty). Open **EC2**: you can see the dashboard and instances.
17. Back in **S3**, select **Create bucket**, enter any unique name and select **Create bucket**. AWS shows an **access denied** error, because `ReadOnlyAccess` doesn't allow `s3:CreateBucket`.
18. Close the private window.

This is least privilege in action: the user can do the job of looking and checking, and nothing more. For real teams, AWS recommends **IAM Identity Center** for people's sign-in, with permission sets that work the same way; IAM users suit labs and special cases.

## Check your work

`practice-auditor` can view resources but gets access denied when trying to create one.

## Clean up

1. In IAM (as your normal identity), open **Users**, select `practice-auditor` > **Delete**, type the name to confirm.
2. Open **User groups**, select `auditors` > **Delete**, confirm.
