# Lab: Put a global load balancer and Cloud Armor in front of Cloud Run

**Goal:** build a global front end the way the network lessons describe: a Cloud Run service reachable only through a global external Application Load Balancer, with a Cloud Armor rate-limiting rule at the edge.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 35 minutes. **This lab costs a little money:** the forwarding rule and the Cloud Armor policy are billed by the hour, roughly a few cents if you finish the clean-up step the same day. Cloud Run's free tier covers the requests.

**Before you start:** continue in the project and region (`us-central1`) from the earlier labs. Enable the APIs if you haven't already:

```bash
gcloud services enable run.googleapis.com compute.googleapis.com
```

## Deploy the service behind the load balancer only

1. Deploy the sample container with ingress limited to internal traffic and Cloud Load Balancing:

   ```bash
   gcloud run deploy front-demo \
     --image=us-docker.pkg.dev/cloudrun/container/hello \
     --region=us-central1 --allow-unauthenticated \
     --ingress=internal-and-cloud-load-balancing
   ```

   Open the `run.app` URL it prints. You get an error page: direct internet traffic is refused. That's intended.

## Build the load balancer

2. Create a serverless network endpoint group (NEG) that points at the service:

   ```bash
   gcloud compute network-endpoint-groups create front-neg \
     --region=us-central1 --network-endpoint-type=serverless \
     --cloud-run-service=front-demo
   ```

3. Create a global backend service and add the NEG to it:

   ```bash
   gcloud compute backend-services create front-bes \
     --global --load-balancing-scheme=EXTERNAL_MANAGED
   gcloud compute backend-services add-backend front-bes \
     --global --network-endpoint-group=front-neg \
     --network-endpoint-group-region=us-central1
   ```

4. Create the URL map, the target HTTP proxy and a forwarding rule on port 80:

   ```bash
   gcloud compute url-maps create front-map --default-service=front-bes
   gcloud compute target-http-proxies create front-proxy --url-map=front-map
   gcloud compute forwarding-rules create front-fr \
     --global --load-balancing-scheme=EXTERNAL_MANAGED \
     --target-http-proxy=front-proxy --ports=80
   ```

5. Get the load balancer's IP address:

   ```bash
   export LB_IP=$(gcloud compute forwarding-rules describe front-fr --global --format="value(IPAddress)")
   echo $LB_IP
   ```

   Wait three to five minutes, then open `http://` followed by the IP in your browser. The Cloud Run hello page appears. In the console, **Network services > Load balancing** shows the load balancer with one serverless NEG backend.

## Add Cloud Armor rate limiting

6. Create a security policy and a rule that allows up to 20 requests a minute from each client IP, and answers `429 Too Many Requests` beyond that:

   ```bash
   gcloud compute security-policies create front-policy \
     --description="Rate limit for front-demo"
   gcloud compute security-policies rules create 1000 \
     --security-policy=front-policy \
     --src-ip-ranges="*" \
     --action=throttle \
     --rate-limit-threshold-count=20 \
     --rate-limit-threshold-interval-sec=60 \
     --conform-action=allow \
     --exceed-action=deny-429 \
     --enforce-on-key=IP
   ```

7. Attach the policy to the backend service:

   ```bash
   gcloud compute backend-services update front-bes \
     --global --security-policy=front-policy
   ```

   In the console, **Network Security > Cloud Armor policies > front-policy** shows the rule and the backend it protects. Allow a minute for the policy to take effect.

## Test the limit

8. Send 40 quick requests and count the response codes:

   ```bash
   for i in $(seq 1 40); do
     curl -s -o /dev/null -w "%{http_code}\n" http://$LB_IP/
   done | sort | uniq -c
   ```

   You'll see about 20 responses with `200` and the rest with `429`. If every response is `200`, wait a minute and run it again.

## Check your work

- `http://LB_IP/` serves the Cloud Run hello page, while the `run.app` URL refuses direct traffic.
- The curl loop shows `429` responses once the limit is reached.

## Clean up

Delete the resources in this order (each depends on the next):

```bash
gcloud compute forwarding-rules delete front-fr --global --quiet
gcloud compute target-http-proxies delete front-proxy --quiet
gcloud compute url-maps delete front-map --quiet
gcloud compute backend-services delete front-bes --global --quiet
gcloud compute network-endpoint-groups delete front-neg --region=us-central1 --quiet
gcloud compute security-policies delete front-policy --quiet
gcloud run services delete front-demo --region=us-central1 --quiet
```
