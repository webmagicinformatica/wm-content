# Lab: Run a serverless function on AWS Lambda and call it from your browser

## Goal

Write a small function in AWS Lambda, give it a public function URL, call it from your browser, and read its logs. You'll see what serverless means: no server to choose or manage, code that runs only when a request arrives, and billing per request.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console in your browser.
- **Time:** about 20 minutes.
- **Cost:** nothing in practice. Lambda's free allowance covers a million requests a month, and this lab sends a few dozen.

## Before you start

Sign in to the AWS Management Console and choose a region near you in the Region menu, for example **Asia Pacific (Mumbai)**. Watch the lesson "Serverless functions compared" first.

## 1. Create the function

1. Search `Lambda` and open **Lambda**. Select **Create function** (some consoles label it **Create Event Function**).
2. Keep **Author from scratch**. Set:
   - **Function name:** `hello-cloudfund`
   - **Runtime:** the newest **Node.js** version in the list.
   - **Architecture:** leave the default.
3. Under **Permissions**, keep **Create a new role with basic Lambda permissions**. Lambda makes an IAM role that lets the function write its logs, and nothing else.
4. Expand **Advanced settings** (called **Additional configurations** in some consoles) and select **Function URL** (or tick **Enable function URL**). For **Auth type**, choose **NONE**: anyone with the URL can call it, which is fine for this practice function.
5. Select **Create function**.

## 2. Write the code

6. In the **Code** tab, open `index.mjs` and replace its contents with:

```javascript
export const handler = async (event) => {
  const name = event.queryStringParameters?.name || "cloud learner";
  console.log(`Greeting ${name}`);
  return {
    statusCode: 200,
    headers: { "content-type": "text/plain" },
    body: `Hello, ${name}! This answer came from AWS Lambda in ${process.env.AWS_REGION}.\n`,
  };
};
```

7. Select **Deploy**. A banner confirms the function was updated.

## 3. Call it

8. At the top of the function page, the **Function overview** shows the **Function URL** (ending in `.lambda-url.<region>.on.aws`). Open it in a new tab. You see `Hello, cloud learner! This answer came from AWS Lambda in ap-south-1.` (with your region).
9. Add `?name=Asha` (or your own name) to the end of the URL and open it again. The greeting uses the name.
10. Refresh the page ten times. Each refresh is one request, one short run of your code.

There is no server in this picture: AWS starts an execution environment when the first request arrives, reuses it for the next few, and removes it when traffic stops.

## 4. Read the logs and metrics

11. Open the **Monitor** tab. You may see about twice as many invocations as refreshes: the browser also asks for a page icon (`/favicon.ico`), which runs your function too. The **Metrics** charts show **Invocations** (your requests) and **Duration** (a few milliseconds each). Charts can take a minute or two to show new points.
12. Select **View CloudWatch logs**. Open the newest log stream. Each request has a `START` line, your `Greeting ...` line and a `REPORT` line with **Duration**, **Billed Duration** and **Memory Size**. The first request also has **Init Duration**: that's the cold start, the time to start a new environment.

Billed duration in milliseconds, times the memory size, is what Lambda charges for, plus a small price per request.

## 5. Change a setting

13. Open the **Configuration** tab > **General configuration** > **Edit**. Note the defaults: **Memory** 128 MB and **Timeout** 3 seconds. Set **Memory** to `256` and select **Save**. More memory also gives the function more CPU. Call the URL again and look at the newest `REPORT` line: **Memory Size** is now 256 MB.

## Check your work

- The function URL answers with your greeting and your region.
- The CloudWatch log stream shows `START`, `Greeting ...` and `REPORT` lines for your requests.

## Clean up

1. In Lambda, select the function > **Actions** > **Delete**, and confirm. The function URL stops working.
2. In **IAM** > **Roles**, search `hello-cloudfund`, select the role named `hello-cloudfund-role-...`, and **Delete** it.
3. In **CloudWatch** > **Log groups**, select `/aws/lambda/hello-cloudfund` > **Actions** > **Delete log group(s)**.

## Troubleshooting

- **The URL answers `{"Message":"Forbidden"}`.** The function URL's auth type is `AWS_IAM`, or its permission is missing. In **Configuration** > **Function URL**, select **Edit**, choose **NONE** and save; the console adds the permission.
- **The URL answers `Internal Server Error`.** The code has an error. Check the newest log stream for the error message, fix the code, and select **Deploy** again.
- **You don't see Advanced settings or a function URL option.** Create the function without it, then add the URL in **Configuration** > **Function URL** > **Create function URL** with auth type **NONE**.
