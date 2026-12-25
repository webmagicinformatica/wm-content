# Lab: Turn a feature on without redeploying, with AWS AppConfig feature flags

**Goal:** store **feature flags** in AWS AppConfig, have a running application poll them with the AppConfig Data API the recommended way (a session token and a minimum poll interval), turn a feature on and change one of its attributes with a deployment while the app keeps running, and see AppConfig reject a flag value that breaks its constraints.

**Where and cost:** your own AWS account, in AWS CloudShell and the AppConfig console (us-east-1). About 25 minutes. AppConfig charges per configuration request and per configuration received (fractions of a thousandth of a dollar each); a few dozen polls cost far under a cent on your credits.

**Before you start:** sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Open **two** CloudShell tabs: one runs the app, the other changes the flags. Run steps 1 to 3 in the first tab.

## 1. An application, an environment and a feature flag profile

```bash
APP=$(aws appconfig create-application --name dva-shop --query Id --output text)
ENV=$(aws appconfig create-environment --application-id $APP --name prod --query Id --output text)
PROFILE=$(aws appconfig create-configuration-profile --application-id $APP --name flags \
  --location-uri hosted --type AWS.AppConfig.FeatureFlags --query Id --output text)
STRATEGY=$(aws appconfig create-deployment-strategy --name dva-instant --deployment-duration-in-minutes 0 \
  --growth-factor 100 --final-bake-time-in-minutes 0 --replicate-to NONE --query Id --output text)
echo "APP=$APP ENV=$ENV PROFILE=$PROFILE STRATEGY=$STRATEGY"
```

Copy the last line: you'll paste it into the second tab. The configuration profile has the type `AWS.AppConfig.FeatureFlags`, so AppConfig checks every version against the feature flag format. The deployment strategy rolls out at once with no bake time, good for a lab; a production strategy rolls out gradually (for example the predefined `AppConfig.Linear50PercentEvery30Seconds`) and watches CloudWatch alarms so that it can roll back.

## 2. The first version: the feature is off

```bash
cat > flags.json <<'EOF'
{
  "version": "1",
  "flags": {
    "new_checkout": {
      "name": "New checkout page",
      "attributes": {"discount_percent": {"constraints": {"type": "number", "minimum": 0, "maximum": 30}}}
    }
  },
  "values": {
    "new_checkout": {"enabled": false, "discount_percent": 0}
  }
}
EOF
aws appconfig create-hosted-configuration-version --application-id $APP --configuration-profile-id $PROFILE \
  --content fileb://flags.json --content-type application/json version-out.json --query VersionNumber --output text
aws appconfig start-deployment --application-id $APP --environment-id $ENV --deployment-strategy-id $STRATEGY \
  --configuration-profile-id $PROFILE --configuration-version 1 --query DeploymentNumber --output text
```

The `flags` part defines each flag and its attributes with **constraints**; the `values` part sets them. The last argument of `create-hosted-configuration-version` (`version-out.json`) is a file the CLI writes the response body to; it is required.

## 3. The application polls the flags

```bash
cat > app.py <<'EOF'
import json
import time

import boto3

data = boto3.client("appconfigdata")
token = data.start_configuration_session(
    ApplicationIdentifier="dva-shop", EnvironmentIdentifier="prod",
    ConfigurationProfileIdentifier="flags", RequiredMinimumPollIntervalInSeconds=15,
)["InitialConfigurationToken"]
flags = {}

while True:
    resp = data.get_latest_configuration(ConfigurationToken=token)
    token = resp["NextPollConfigurationToken"]  # always use the newest token
    body = resp["Configuration"].read()
    if body:  # empty means "no change since your last call"
        flags = json.loads(body)
        print(time.strftime("%H:%M:%S"), "new flags received:", flags)
    checkout = flags.get("new_checkout", {})
    page = f"NEW checkout, {checkout.get('discount_percent', 0)}% off" if checkout.get("enabled") else "classic checkout"
    print(time.strftime("%H:%M:%S"), "serving:", page)
    time.sleep(resp["NextPollIntervalInSeconds"])
EOF
python3 app.py
```

After a few seconds the app prints the flags it received and `serving: classic checkout`, then polls every 15 seconds. Leave it running.

How the AppConfig Data API works:

- `start_configuration_session` returns a token.
- Each `get_latest_configuration` call returns the configuration **only if it changed** since the last call. Otherwise it returns an empty body, which is cheap.
- Each call also returns the next token to use and the time to wait.

In AWS Lambda, ECS and EKS, the **AWS AppConfig Agent** (a Lambda extension or a sidecar) does this polling and caching for you, and your code reads the flags from `localhost:2772`.

## 4. Turn the feature on while the app runs

In the **second** tab, paste the `APP=... ENV=...` line you copied, then:

```bash
sed -e 's/"enabled": false, "discount_percent": 0/"enabled": true, "discount_percent": 15/' flags.json > flags-v2.json
aws appconfig create-hosted-configuration-version --application-id $APP --configuration-profile-id $PROFILE \
  --content fileb://flags-v2.json --content-type application/json version-out.json --query VersionNumber --output text
aws appconfig start-deployment --application-id $APP --environment-id $ENV --deployment-strategy-id $STRATEGY \
  --configuration-profile-id $PROFILE --configuration-version 2 --query DeploymentNumber --output text
```

Switch to the first tab. Within about 15 seconds the app prints `new flags received` and then `serving: NEW checkout, 15% off`. No code was redeployed and the process never restarted.

## 5. A bad value is rejected

Still in the second tab, try a discount above the constraint's maximum of 30:

```bash
sed -e 's/"enabled": false, "discount_percent": 0/"enabled": true, "discount_percent": 80/' flags.json > flags-bad.json
aws appconfig create-hosted-configuration-version --application-id $APP --configuration-profile-id $PROFILE \
  --content fileb://flags-bad.json --content-type application/json version-out.json
```

The call fails with `BadRequestException`, saying the value doesn't meet the constraint. The bad configuration never becomes a version, so it can't be deployed. For freeform configuration profiles, you add your own **validators** instead: a JSON Schema or a Lambda function.

## 6. Look at it in the console

Open **AWS AppConfig**, choose `dva-shop`, the `flags` profile, and the flag `new_checkout`: the console shows its state and attribute. Open the `prod` environment and its **Deployments** list: two deployments, both **Complete**.

Back in the first tab, press **Ctrl+C** to stop the app.

## Check your work

- The app switched from `classic checkout` to `NEW checkout, 15% off` without restarting.
- The version with `discount_percent` 80 was rejected with `BadRequestException`.
- The `prod` environment shows two completed deployments.

## Clean up

In either tab (the second has the variables):

```bash
for v in 1 2; do aws appconfig delete-hosted-configuration-version --application-id $APP --configuration-profile-id $PROFILE --version-number $v; done
aws appconfig delete-configuration-profile --application-id $APP --configuration-profile-id $PROFILE --deletion-protection-check BYPASS
aws appconfig delete-environment --application-id $APP --environment-id $ENV --deletion-protection-check BYPASS
aws appconfig delete-application --application-id $APP
aws appconfig delete-deployment-strategy --deployment-strategy-id $STRATEGY
rm -f flags.json flags-v2.json flags-bad.json version-out.json app.py
```

`--deletion-protection-check BYPASS` skips AppConfig's deletion protection, which can block deleting a profile or environment that an application read recently. Resources less than an hour old are normally exempt, so the flag is a safety net here.

## Troubleshooting

- **`ConflictException` on `start-deployment`**: a deployment is still running in the environment; check it with `aws appconfig list-deployments --application-id $APP --environment-id $ENV` and try again.
- **The app never sees version 2**: check the deployment state with `aws appconfig get-deployment --application-id $APP --environment-id $ENV --deployment-number 2 --query State`; it should be `COMPLETE`.
- **`BadRequestException` on version 2**: the `sed` didn't match; check `flags-v2.json` contains `"enabled": true`.
- **The second tab has no variables**: paste the `APP=... ENV=... PROFILE=... STRATEGY=...` line from step 1, or look up the IDs with `aws appconfig list-applications`.
