# Lab: Protect an HTTP API with a Cognito JWT authorizer and scopes

**Goal:** put an Amazon API Gateway **HTTP API** in front of a Lambda function, protect one route with a **JWT authorizer** that trusts an Amazon Cognito user pool, sign in a test user to get tokens, call the API with and without a token, require an **OAuth scope** on a second route, and read the token's claims inside the function.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS console (us-east-1). About 30 minutes. A few dozen HTTP API requests and Lambda invocations cost a fraction of a cent on your credits; one test user is far inside Cognito's monthly free tier of active users.

**Before you start:** sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Use one CloudShell tab for the whole lab.

## 1. A user pool, an app client and a test user

```bash
POOL=$(aws cognito-idp create-user-pool --pool-name dva-api-users --query UserPool.Id --output text)
CLIENT=$(aws cognito-idp create-user-pool-client --user-pool-id $POOL --client-name dva-cli \
  --explicit-auth-flows ALLOW_USER_PASSWORD_AUTH ALLOW_REFRESH_TOKEN_AUTH \
  --query UserPoolClient.ClientId --output text)
read -s -p "Choose a password for the test user (8+ chars, upper, lower, number, and a symbol other than , = \" \\): " PW; echo
aws cognito-idp admin-create-user --user-pool-id $POOL --username ana@example.com \
  --user-attributes Name=email,Value=ana@example.com Name=email_verified,Value=true \
  --message-action SUPPRESS --query User.UserStatus --output text
aws cognito-idp admin-set-user-password --user-pool-id $POOL --username ana@example.com --password "$PW" --permanent
echo "$POOL $CLIENT"
```

`ALLOW_USER_PASSWORD_AUTH` lets this command-line client sign in with a username and password, which is handy for testing. A real web or mobile app would use the hosted login pages or `USER_SRP_AUTH`, which never sends the password itself. `--message-action SUPPRESS` stops Cognito emailing the made-up address.

## 2. A function that reads the caller's claims

```bash
cat > lambda-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
ROLE_ARN=$(aws iam create-role --role-name dva-api-fn-role --assume-role-policy-document file://lambda-trust.json \
  --query Role.Arn --output text)
aws iam attach-role-policy --role-name dva-api-fn-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
cat > app.py <<'EOF'
import json


def lambda_handler(event, context):
    claims = event.get("requestContext", {}).get("authorizer", {}).get("jwt", {}).get("claims", {})
    return {
        "statusCode": 200,
        "headers": {"content-type": "application/json"},
        "body": json.dumps({"route": event["routeKey"], "user": claims.get("username"),
                            "token_use": claims.get("token_use"), "scope": claims.get("scope")}),
    }
EOF
zip -q fn.zip app.py
sleep 10
FN_ARN=$(aws lambda create-function --function-name dva-api --runtime python3.13 --handler app.lambda_handler \
  --role $ROLE_ARN --zip-file fileb://fn.zip --query FunctionArn --output text)
```

With a JWT authorizer, API Gateway has already checked the token before the function runs, and passes the verified claims in `requestContext.authorizer.jwt.claims`. The function doesn't need to check signatures itself.

## 3. The HTTP API with a public route and a protected route

```bash
API=$(aws apigatewayv2 create-api --name dva-orders-api --protocol-type HTTP --query ApiId --output text)
INTEG=$(aws apigatewayv2 create-integration --api-id $API --integration-type AWS_PROXY \
  --integration-uri $FN_ARN --payload-format-version 2.0 --query IntegrationId --output text)
AUTH=$(aws apigatewayv2 create-authorizer --api-id $API --name cognito --authorizer-type JWT \
  --identity-source '$request.header.Authorization' \
  --jwt-configuration Audience=$CLIENT,Issuer=https://cognito-idp.us-east-1.amazonaws.com/$POOL \
  --query AuthorizerId --output text)
aws apigatewayv2 create-route --api-id $API --route-key 'GET /health' --target integrations/$INTEG --query RouteKey --output text
aws apigatewayv2 create-route --api-id $API --route-key 'GET /orders' --target integrations/$INTEG \
  --authorization-type JWT --authorizer-id $AUTH --query RouteKey --output text
aws apigatewayv2 create-stage --api-id $API --stage-name '$default' --auto-deploy --query StageName --output text
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws lambda add-permission --function-name dva-api --statement-id apigw --action lambda:InvokeFunction \
  --principal apigateway.amazonaws.com --source-arn "arn:aws:execute-api:us-east-1:$ACCOUNT:$API/*" \
  --query Statement --output text > /dev/null
URL=https://$API.execute-api.us-east-1.amazonaws.com
echo $URL
```

The authorizer trusts tokens whose **issuer** is your user pool and whose **audience** is your app client. ID tokens carry the client ID in `aud`; access tokens carry it in `client_id`, and API Gateway accepts either. The `$default` stage with auto-deploy publishes every change at once.

## 4. Call without and with a token

```bash
curl -s -o /dev/null -w "health: %{http_code}\n" $URL/health
curl -s -o /dev/null -w "orders, no token: %{http_code}\n" $URL/orders
curl -s -o /dev/null -w "orders, bad token: %{http_code}\n" -H "Authorization: Bearer not.a.token" $URL/orders
```

Output: `200`, `401`, `401`. The `/orders` route was refused by API Gateway without invoking the function, so you pay nothing for the function on rejected calls.

Now sign in and call again with the access token:

```bash
read ACCESS ID <<< $(aws cognito-idp initiate-auth --client-id $CLIENT --auth-flow USER_PASSWORD_AUTH \
  --auth-parameters "{\"USERNAME\": \"ana@example.com\", \"PASSWORD\": \"$PW\"}" \
  --query 'AuthenticationResult.[AccessToken, IdToken]' --output text)
curl -s -H "Authorization: Bearer $ACCESS" $URL/orders; echo
curl -s -H "Authorization: Bearer $ID" $URL/orders; echo
```

Both return `200` with your claims: the access token says `"token_use": "access"` and has a `scope` of `aws.cognito.signin.user.admin`; the ID token says `"token_use": "id"` and has no scope. (With an ID token, `username` appears as `cognito:username`, so the function shows `null`.) Tokens are valid for one hour by default.

Look inside the access token (its middle part is base64url-encoded JSON; this is decoding, not verifying):

```bash
python3 -c "import sys,base64,json; p=sys.argv[1].split('.')[1]; print(json.dumps(json.loads(base64.urlsafe_b64decode(p+'='*(-len(p)%4))), indent=1))" "$ACCESS"
```

You see `iss`, `client_id`, `token_use`, `scope`, `exp` and `sub`. API Gateway checks the signature against the user pool's public keys, the issuer, the audience and the expiry.

## 5. Require a scope

Add a route that needs a scope your user's token doesn't have:

```bash
aws apigatewayv2 create-route --api-id $API --route-key 'DELETE /orders' --target integrations/$INTEG \
  --authorization-type JWT --authorizer-id $AUTH --authorization-scopes orders/admin --query RouteKey --output text
sleep 5
curl -s -o /dev/null -w "delete with access token: %{http_code}\n" -X DELETE -H "Authorization: Bearer $ACCESS" $URL/orders
```

Output: `403`. The token is valid (it passed authentication), but it isn't **authorized** for this route: it lacks the `orders/admin` scope. That's the difference between `401` (who are you?) and `403` (you can't do this).

Custom scopes such as `orders/admin` come from a **resource server** in the user pool and are granted through the OAuth flows of the hosted login pages or client credentials. Read about them in the console: open **Amazon Cognito**, your pool `dva-api-users`, **Branding** (or **App integration**), **Domain** and **Resource servers**. Don't create them in this lab.

## Check your work

- `/health` returns 200 with no token; `/orders` returns 401 without a valid token.
- `/orders` returns 200 with your access token and shows your username and scope.
- `DELETE /orders` returns 403 because the token lacks `orders/admin`.

## Clean up

```bash
aws apigatewayv2 delete-api --api-id $API
aws lambda delete-function --function-name dva-api
aws iam detach-role-policy --role-name dva-api-fn-role --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name dva-api-fn-role
aws cognito-idp delete-user-pool --user-pool-id $POOL
aws logs delete-log-group --log-group-name /aws/lambda/dva-api
unset PW ACCESS ID
rm -f lambda-trust.json app.py fn.zip
```

## Troubleshooting

- **`InvalidPasswordException`**: the password needs at least 8 characters with upper case, lower case, a number and a symbol; run `admin-set-user-password` again.
- **`NotAuthorizedException: USER_PASSWORD_AUTH flow not enabled for this client`**: the app client is missing `ALLOW_USER_PASSWORD_AUTH`; check `--explicit-auth-flows`.
- **401 even with a fresh token**: check the issuer has no trailing slash and holds your pool ID, and the audience is your client ID: `aws apigatewayv2 get-authorizer --api-id $API --authorizer-id $AUTH`.
- **`{"message":"Internal Server Error"}` with a valid token**: API Gateway couldn't invoke the function; run the `add-permission` command again.
- **`delete-user-pool` fails with deletion protection**: run `aws cognito-idp update-user-pool --user-pool-id $POOL --deletion-protection INACTIVE` first.
