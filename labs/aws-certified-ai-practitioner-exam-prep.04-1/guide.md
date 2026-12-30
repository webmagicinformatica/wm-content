# Lab: Tour SageMaker AI and read a JumpStart model card without deploying anything

**Goal:** Find where the main Amazon SageMaker AI features live in the console. Then read one foundation model's card in SageMaker JumpStart and record the facts you would use to choose it, without deploying anything.

**Where and cost:** Your own AWS account, in the AWS console in your browser, Region US East (N. Virginia) `us-east-1`. Time: about 12 minutes. Browsing the console and reading model cards costs nothing. Costs start only when compute runs: an endpoint, a training job, or a running JupyterLab or Code Editor space. This lab avoids all three. If the console asks you to create a SageMaker AI domain, the domain's storage can bill a small amount while it exists, so the clean-up deletes it. Check the current SageMaker AI pricing page if you are unsure.

**Before you start:**
- Sign in as the admin user you set up in the account lab (not the root user). Your monthly budget alert should already exist.
- Have a text file or notebook ready for your notes.

## Find the lifecycle features in the console

1. In the console search bar at the top, type `SageMaker AI` and open **Amazon SageMaker AI**. You may also see **Amazon SageMaker** (the unified studio for data and AI). This lab uses **Amazon SageMaker AI**.
2. In the top bar, check that the Region is **US East (N. Virginia)**. If it isn't, select it now.
3. Look at the left navigation menu. Menu names change from time to time. If you can't find an item, type its name into the console search bar, or check the current SageMaker AI documentation. Find each feature below and note where it is:
   - **Studio** and **Canvas**: usually under **Applications and IDEs**.
   - **Ground Truth**: its own menu group, with **Labeling jobs** and **Labeling workforces**.
   - **Pipelines**, **Model Registry** and **Model Monitor**: some versions show these in the console menu. Others show them only inside Studio, as **Pipelines** and **Models** in Studio's left menu, with monitoring on an endpoint's details. Note which is true in your console.
   Since 30 July 2026, **Ground Truth**, **Clarify** and **Model Monitor** are closed to new customers. If your account doesn't show them, find them in the SageMaker AI Developer Guide instead; the exam may still ask about them.
4. Don't create anything on these pages. In particular, don't create a labeling job or a notebook instance.

## Open JumpStart and browse foundation models

5. Look for **JumpStart** in the left menu.
   - If you see **JumpStart > Foundation models**, open it and go to step 7.
   - If JumpStart is only available inside Studio, go to step 6.
6. Choose **Applications and IDEs > Studio**.
   - If a domain already exists, select your user profile and choose **Open Studio**.
   - If the console asks you to set up a domain, choose **Set up for single user (Quick setup)** and wait until the domain shows as ready. This can take several minutes.
   - In Studio, choose **JumpStart** in the left menu. Opening Studio does not start a paid space. Do not open **JupyterLab** or **Code Editor**.
7. Filter the model list by task. For example, choose **Text generation** under the task or use-case filter. The list narrows to models for that task.
8. Choose one model from a provider you recognise and open its detail page, which is its model card.

## Read the model card without deploying

9. Record these four facts in your notes:
   - **Provider:** the company or community that publishes the model.
   - **Licence:** the licence name, for example an open-source licence or a proprietary end-user licence agreement.
   - **Supported tasks:** what the card says the model can do.
   - **Instance types:** the default or recommended instance type for hosting it. If the card shows this only inside a deployment form, write "not shown on card" and don't open the form.
10. **Do not choose Deploy, Train, Fine-tune or Evaluate.** Each one starts paid compute.

## Connect features to pipeline stages

11. In your notes, write three lines, one for each feature, naming the ML pipeline stage it supports:
    - **SageMaker Data Wrangler** (in current versions it opens from inside SageMaker Canvas; check the documentation)
    - **SageMaker Clarify**
    - **SageMaker Model Monitor**

    Compare your lines with this answer:
    - Data Wrangler supports data preparation.
    - Clarify supports evaluation and responsible AI: bias detection before and after training, and feature explanations.
    - Model Monitor supports monitoring in production: detecting data and quality drift so you know when to retrain.

## Check your work

You are done when all three of these are true:
- You can point to where Studio, Canvas, Ground Truth, Pipelines, Model Registry and Model Monitor live, whether in the console menu or in Studio (or, for the features closed to new customers, you noted that your account doesn't show them).
- Your notes show one JumpStart model's provider, licence, supported tasks and instance type (or "not shown on card"), plus your three pipeline-stage lines.
- Nothing is deployed. On the **Inference > Endpoints** page in the console, there is no endpoint from today.

## Clean up

The next lab in this section uses only a spreadsheet, so keep nothing from this one.

**If you did not create a domain,** there is nothing to clean up.

**If you created a domain in step 6,** delete it, so no storage keeps billing. Work in the SageMaker AI console under **Admin configurations > Domains** and select your domain. Tab names can differ. If they do, follow "Delete a domain" in the SageMaker AI Developer Guide.

1. On the **Space management** tab, delete any spaces. On the **User profiles** tab, open the user profile, delete any apps listed with status **InService** or **Ready**, then delete the user profile.
2. Wait until no apps or profiles remain. Then, on the **Domain settings** tab, choose **Delete domain** and confirm.
3. Open the **Amazon EFS** console in `us-east-1`. If a file system created for the domain is still there, delete it.
4. Optional: in **IAM > Roles**, delete the `AmazonSageMaker-ExecutionRole-...` role that quick setup created, if you won't use it again.

**CLI fallback.** This runs from the AWS CLI on your own computer, signed in as your admin user. Replace `d-exampledomain` and `default-user` with the values the first two commands return. Run `delete-app` once per app listed, and `delete-space` once per space.

```bash
aws sagemaker list-domains --region us-east-1
aws sagemaker list-apps --domain-id-equals d-exampledomain --region us-east-1
aws sagemaker delete-app --domain-id d-exampledomain --user-profile-name default-user --app-type JupyterServer --app-name default --region us-east-1
aws sagemaker list-spaces --domain-id-equals d-exampledomain --region us-east-1
aws sagemaker delete-space --domain-id d-exampledomain --space-name my-space --region us-east-1
aws sagemaker delete-user-profile --domain-id d-exampledomain --user-profile-name default-user --region us-east-1
aws sagemaker delete-domain --domain-id d-exampledomain --retention-policy HomeEfsFileSystem=Delete --region us-east-1
```

What each command returns:
- The `list-*` commands print JSON. Use it to find your domain ID, app names and space names.
- The `delete-*` commands print nothing when they succeed.
- When `list-domains` no longer shows the domain, it is gone. The `HomeEfsFileSystem=Delete` option also removes its EFS file system.
