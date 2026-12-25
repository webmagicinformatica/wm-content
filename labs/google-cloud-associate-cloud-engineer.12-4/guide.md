# Lab: Put a global external Application Load Balancer in front of a managed instance group

**Goal:** build the most common load balancer on Google Cloud piece by piece, so each component makes sense on the exam. You create a managed instance group of web servers, a health check, a backend service, a URL map, a target proxy and a forwarding rule, then watch the load balancer spread requests across VMs and stop sending to an unhealthy one.

**Where and cost:** your `ace-lab` project, in Cloud Shell. About 35 minutes. Two `e2-small` VMs and the forwarding rule (about US$0.025 an hour) for under an hour cost well under a dollar. Delete everything at the end; the forwarding rule charges while it exists.

**Before you start:** watch the lesson "Cloud Load Balancing: choosing a load balancer, and Network Service Tiers". Continue in the project from the first lab, using the `default` network. The instance template is like the one in the instance group lab; this lab creates its own so it stands alone.

## Step 1: Create the instance group

```bash
export REGION=us-central1
gcloud compute instance-templates create lb-web-tpl --machine-type=e2-small \
  --image-family=debian-12 --image-project=debian-cloud --tags=lb-web \
  --metadata=startup-script='#! /bin/bash
apt-get update && apt-get install -y nginx
echo "Served by $(hostname)" > /var/www/html/index.html'
gcloud compute instance-groups managed create lb-web-mig --region=$REGION \
  --template=lb-web-tpl --size=2
gcloud compute instance-groups managed set-named-ports lb-web-mig --region=$REGION \
  --named-ports=http:80
```

The group starts two VMs in different zones. The named port `http:80` tells the backend service which port to use.

## Step 2: Allow the load balancer and its health checks in

Google's front ends and health checkers connect from `130.211.0.0/22` and `35.191.0.0/16`. The VMs need no other inbound access.

```bash
gcloud compute firewall-rules create lb-allow-google --network=default \
  --allow=tcp:80 --source-ranges=130.211.0.0/22,35.191.0.0/16 --target-tags=lb-web
gcloud compute health-checks create http lb-hc --port=80 --request-path=/
```

## Step 3: Build the load balancer

1. A backend service groups the backends and uses the health check:

   ```bash
   gcloud compute backend-services create lb-web-be --global \
     --protocol=HTTP --port-name=http --health-checks=lb-hc \
     --load-balancing-scheme=EXTERNAL_MANAGED
   gcloud compute backend-services add-backend lb-web-be --global \
     --instance-group=lb-web-mig --instance-group-region=$REGION
   ```

2. The URL map sends all paths to that backend service; the proxy and forwarding rule give it a public address:

   ```bash
   gcloud compute url-maps create lb-web-map --default-service=lb-web-be
   gcloud compute target-http-proxies create lb-web-proxy --url-map=lb-web-map
   gcloud compute forwarding-rules create lb-web-rule --global \
     --load-balancing-scheme=EXTERNAL_MANAGED \
     --target-http-proxy=lb-web-proxy --ports=80
   export LB_IP=$(gcloud compute forwarding-rules describe lb-web-rule --global --format="value(IPAddress)")
   echo $LB_IP
   ```

   The last command prints the load balancer's public address.

**UI alternative:** **Network services > Load balancing > Create load balancer**, choose **Application Load Balancer (HTTP/S)**, **Public facing**, **Global**, and follow the frontend, backend and routing pages. The console shows the same pieces you created.

## Step 4: Watch it balance

1. Check backend health. It takes two or three minutes after the VMs install nginx:

   ```bash
   gcloud compute backend-services get-health lb-web-be --global \
     --flatten="status.healthStatus[]" \
     --format="table(status.healthStatus.instance.basename(),status.healthStatus.healthState)"
   ```

   Repeat until both instances are `HEALTHY`.

2. Send requests:

   ```bash
   for i in $(seq 1 10); do curl -s http://$LB_IP/; done
   ```

   The lines say `Served by` with both VM names. A new load balancer can return `404` or `502` for a few minutes before its configuration has spread; wait and try again.

## Step 5: Make one backend unhealthy

Stop nginx on one VM and see the load balancer route around it:

```bash
VM=$(gcloud compute instance-groups managed list-instances lb-web-mig --region=$REGION --format="value(name)" --limit=1)
VM_ZONE=$(gcloud compute instance-groups managed list-instances lb-web-mig --region=$REGION --format="value(zone.basename())" --limit=1)
gcloud compute ssh $VM --zone=$VM_ZONE --command="sudo systemctl stop nginx"
sleep 30
gcloud compute backend-services get-health lb-web-be --global \
  --flatten="status.healthStatus[]" \
  --format="table(status.healthStatus.instance.basename(),status.healthStatus.healthState)"
for i in $(seq 1 6); do curl -s http://$LB_IP/; done
```

The stopped VM shows `UNHEALTHY`, and every response comes from the other VM. Users see no errors. Start nginx again with `sudo systemctl start nginx` on the same VM and it returns to the rotation.

The VMs in the default network allow SSH from anywhere by default; if your project removed that rule, add `--tunnel-through-iap` and an IAP firewall rule.

Write down for your notes which load balancer you'd choose instead for TCP or UDP traffic (a Network Load Balancer) and for traffic that stays inside the VPC (an internal Application Load Balancer).

## Check your work

- Both backends were `HEALTHY` and responses came from both VMs.
- With nginx stopped on one VM, all responses came from the other.

## Clean up

Delete in this order:

```bash
gcloud compute forwarding-rules delete lb-web-rule --global --quiet
gcloud compute target-http-proxies delete lb-web-proxy --quiet
gcloud compute url-maps delete lb-web-map --quiet
gcloud compute backend-services delete lb-web-be --global --quiet
gcloud compute health-checks delete lb-hc --quiet
gcloud compute instance-groups managed delete lb-web-mig --region=$REGION --quiet
gcloud compute instance-templates delete lb-web-tpl --quiet
gcloud compute firewall-rules delete lb-allow-google --quiet
```

## Troubleshooting

- **Backends stay `UNHEALTHY`.** The firewall rule for `130.211.0.0/22` and `35.191.0.0/16` is missing, or nginx isn't installed yet. Wait a few minutes after creating the group.
- **`502` responses after the backends are healthy.** The load balancer configuration takes a few minutes to spread. Wait and retry.
- **`The resource ... is already being used by ...` on clean-up.** Delete in the order shown: forwarding rule first, instance template last.
