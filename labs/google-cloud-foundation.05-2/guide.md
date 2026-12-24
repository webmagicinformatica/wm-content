# Lab: Put a global external Application Load Balancer in front of your managed instance group

**Goal**: build a global external Application Load Balancer, piece by piece, in front of the `web` managed instance group, reach it on one global IP address, and watch it spread requests across healthy VMs.

**Where and cost**: your lab project, in Cloud Shell and the console. About 35 minutes. A load balancer's forwarding rule has an hourly charge while it exists, and the VMs and Cloud NAT add a few cents more. Expect well under a dollar if you clean up at the end of the lab. Don't leave this running overnight.

**Before you start**

- Continue in Cloud Shell with your lab project, and check `echo $PROJECT_ID $REGION`.
- You need the `web` managed instance group, the `web-hc` health check and the `allow-health-checks` firewall rule from Lab 04-2, and the `allow-iap-ssh` rule and `default-nat` from Lab 04-1. Check:

  ```bash
  gcloud compute instance-groups managed list-instances web --region=$REGION
  gcloud compute health-checks list
  ```

- If you deleted them, recreate them by repeating these parts of Lab 04-2: the `web-v1` template, **Allow health checks and create one**, and the first step of **Create the regional managed instance group** (create the group and set the named port). Cloud NAT from Lab 04-1 must also exist.

## Check the named port

The load balancer sends traffic to a named port on the group, not to a number:

```bash
gcloud compute instance-groups managed set-named-ports web --region=$REGION --named-ports=http:80
gcloud compute instance-groups get-named-ports web --region=$REGION
```

The second command lists `http 80`.

## Create the backend service

The backend service lists the backends and the health check that decides which ones get traffic.

```bash
gcloud compute backend-services create web-backend --global \
  --load-balancing-scheme=EXTERNAL_MANAGED --protocol=HTTP \
  --port-name=http --health-checks=web-hc

gcloud compute backend-services add-backend web-backend --global \
  --instance-group=web --instance-group-region=$REGION \
  --balancing-mode=UTILIZATION --max-utilization=0.8
```

## Create the front end

1. A URL map decides which backend gets each request. With one backend, everything goes to `web-backend`:

   ```bash
   gcloud compute url-maps create web-map --default-service=web-backend
   ```

2. A target HTTP proxy receives the request and consults the URL map:

   ```bash
   gcloud compute target-http-proxies create web-proxy --url-map=web-map
   ```

3. Reserve a global IPv4 address, so it never changes:

   ```bash
   gcloud compute addresses create web-ip --global --ip-version=IPV4
   export LB_IP=$(gcloud compute addresses describe web-ip --global --format="value(address)")
   echo $LB_IP
   ```

4. A global forwarding rule ties the address and port 80 to the proxy:

   ```bash
   gcloud compute forwarding-rules create web-rule --global \
     --load-balancing-scheme=EXTERNAL_MANAGED --address=web-ip \
     --target-http-proxy=web-proxy --ports=80
   ```

5. In the console, **Network services > Load balancing** now shows `web-map` as an **Application Load Balancer (HTTP/S)**, **Global**, **External**. Open it to see the front end, the routing rules and the backend in one picture.

## Wait for it to become healthy

```bash
gcloud compute backend-services get-health web-backend --global
```

Each VM shows `healthState: HEALTHY`. A new load balancer takes a few minutes to be ready worldwide: until then, curl may return a 404 or 502 error, or not connect at all. Wait and try again.

## Watch requests spread across VMs

```bash
for i in $(seq 1 10); do curl -s http://$LB_IP; echo; done
```

The responses name more than one VM, for example `Version 2 from web-abcd` and `Version 2 from web-wxyz`. The same address works from your own browser, from anywhere: open `http://` followed by the IP. Google's edge accepted each request close to you and sent it to a healthy backend in `us-central1`.

## Send some load

1. Send a few thousand requests in the background:

   ```bash
   for i in $(seq 1 3000); do curl -s -o /dev/null http://$LB_IP; done &
   ```

2. In the console, open the load balancer and its **Monitoring** tab. Within a few minutes it shows the request rate and where requests came from. Open **Compute Engine > Instance groups > web > Monitoring** to see CPU.
3. A static page is light work, so CPU may stay below the 60% autoscaling target. To watch the autoscaler react, make every VM in the group busy for five minutes:

   ```bash
   gcloud compute instance-groups managed list-instances web --region=$REGION \
     --format="value(name,zone.basename())" | while read NAME VMZONE; do
     gcloud compute ssh $NAME --zone=$VMZONE --tunnel-through-iap \
       --command="nohup timeout 300 sh -c 'yes > /dev/null & yes > /dev/null & wait' > /dev/null 2>&1 &" < /dev/null
   done
   ```

   Within a few minutes, the group's **Details** tab shows a recommended size above 2, and one or two more VMs start. After the load stops, the autoscaler waits about ten minutes before it scales back in.

## Check your work

- `curl http://$LB_IP` returns pages naming more than one VM.
- `gcloud compute backend-services get-health web-backend --global` shows every instance `HEALTHY`.

## Clean up

Load balancers cost money while they exist, so delete everything in this order (each part is in use by the one before it):

```bash
gcloud compute forwarding-rules delete web-rule --global --quiet
gcloud compute target-http-proxies delete web-proxy --quiet
gcloud compute url-maps delete web-map --quiet
gcloud compute backend-services delete web-backend --global --quiet
gcloud compute addresses delete web-ip --global --quiet
gcloud compute instance-groups managed delete web --region=$REGION --quiet
gcloud compute health-checks delete web-hc --quiet
gcloud compute instance-templates delete web-v1 web-v2 --quiet
gcloud compute firewall-rules delete allow-health-checks allow-iap-ssh --quiet
gcloud compute routers nats delete default-nat --router=default-router --region=$REGION --quiet
gcloud compute routers delete default-router --region=$REGION --quiet
```

If `web-v2` doesn't exist because you recreated only `web-v1`, delete just `web-v1`. Run `gcloud compute instances list` to confirm no VMs are left. Keep the lab project for the next lab; the last lab deletes it.
