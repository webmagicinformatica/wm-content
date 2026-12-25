# Lab: Fail over between two regions with Azure Traffic Manager priority routing

**Goal:** design a simple active-passive, multi-region web front end: deploy the same web app in two regions, put Azure Traffic Manager in front with priority routing and health probes, stop the primary and watch DNS send users to the secondary.

**Where and cost:** your own Azure subscription: Azure Cloud Shell (Bash) and the Azure portal. About 30 minutes. The two App Service plans use the Free (F1) tier. Traffic Manager bills per million DNS queries and per monitored endpoint each month, prorated: an hour costs a fraction of a cent. Delete everything the same day.

**Before you start:** sign in as Owner or Contributor of the practice subscription and open Cloud Shell (Bash). Watch the lessons on network solutions and global load balancing in this section.

## 1. Two web apps in two regions

```bash
RG=rg-az305-tm
az group create -n $RG -l westeurope
APP1=app-az305-we-$RANDOM
APP2=app-az305-ne-$RANDOM
az appservice plan create -g $RG -n plan-az305-we -l westeurope --sku F1 --is-linux
az appservice plan create -g $RG -n plan-az305-ne -l northeurope --sku F1 --is-linux
az webapp create -g $RG -n $APP1 -p plan-az305-we --runtime "NODE:22-lts"
az webapp create -g $RG -n $APP2 -p plan-az305-ne --runtime "NODE:22-lts"
for A in $APP1 $APP2; do curl -s -o /dev/null -w "$A %{http_code}\n" https://$A.azurewebsites.net/; done
```

Expected: both return `200` (the default App Service page; the first call can take 20 seconds while the app starts).

## 2. Create the Traffic Manager profile

```bash
DNS=tm-az305-$RANDOM
az network traffic-manager profile create -g $RG -n tm-az305 --routing-method Priority \
  --unique-dns-name $DNS --ttl 30 --protocol HTTPS --port 443 --path / \
  --interval 10 --timeout 5 --max-failures 2
az network traffic-manager endpoint create -g $RG --profile-name tm-az305 -n primary-we \
  --type externalEndpoints --target $APP1.azurewebsites.net --priority 1 \
  --custom-headers host=$APP1.azurewebsites.net
az network traffic-manager endpoint create -g $RG --profile-name tm-az305 -n secondary-ne \
  --type externalEndpoints --target $APP2.azurewebsites.net --priority 2 \
  --custom-headers host=$APP2.azurewebsites.net
echo "Profile: $DNS.trafficmanager.net"
```

Design notes:

- **Priority** routing sends everyone to the healthy endpoint with the lowest priority number: active-passive. **Performance**, **Weighted** and **Geographic** suit other designs.
- The apps are added as **external** endpoints because Azure (App Service) endpoints need the Standard tier or higher. The custom `host` header makes each health probe reach the right app.
- A probe every 10 seconds with 2 allowed failures, plus a 30-second DNS TTL, means failover in about a minute. A 10-second interval is billed as fast endpoint health checks, at a higher price per endpoint than the 30-second default, so production profiles often keep 30 seconds.

## 3. Check health and DNS

Wait a minute for the first probes, then:

```bash
az network traffic-manager endpoint list -g $RG --profile-name tm-az305 \
  --query "[].{name:name, priority:priority, status:endpointMonitorStatus}" -o table
nslookup $DNS.trafficmanager.net
```

Expected: both endpoints `Online`, and `nslookup` shows `$DNS.trafficmanager.net` as an alias (CNAME) for `$APP1.azurewebsites.net`, the primary. Traffic Manager works only at the DNS level: clients then connect straight to the app it named. (In a real design you'd add your own domain to both apps and point it at the profile with a CNAME.)

## 4. Fail over

Stop the primary app, which makes it return `403` to the probes:

```bash
az webapp stop -g $RG -n $APP1
sleep 60
az network traffic-manager endpoint list -g $RG --profile-name tm-az305 \
  --query "[].{name:name, status:endpointMonitorStatus}" -o table
nslookup $DNS.trafficmanager.net
```

Expected: `primary-we` is `Degraded` and the name now resolves to `$APP2.azurewebsites.net` in North Europe. If it still shows the primary, wait 30 seconds for the cached answer to expire and run `nslookup` again.

Fail back:

```bash
az webapp start -g $RG -n $APP1
sleep 60
nslookup $DNS.trafficmanager.net
```

The primary is `Online` again and DNS returns it.

## 5. Compare with Front Door

Traffic Manager is DNS-based and works for any protocol, but clients keep a cached answer until the TTL expires. **Azure Front Door** is a global layer-7 reverse proxy: one anycast address, failover without waiting for DNS, TLS offload, caching and a web application firewall, for HTTP(S) only. Write down which you'd choose for: a global HTTPS shop with a WAF requirement, and a multi-region TCP game service.

## Check your work

- With both apps running, the profile resolves to the West Europe app.
- With the primary stopped, `primary-we` is `Degraded` and the profile resolves to the North Europe app.
- You chose Traffic Manager or Front Door for the two workloads, with a reason.

## Clean up

```bash
az group delete -n rg-az305-tm --yes
```

## Troubleshooting

- **Endpoints stay `CheckingEndpoint`:** wait another minute; probes start shortly after the endpoint is created.
- **An endpoint is `Degraded` while the app runs:** the probe can't reach it. Check the `host` custom header matches the app's name, and that `https://<app>.azurewebsites.net/` returns `200`.
- **`nslookup` isn't found:** use `dig +short $DNS.trafficmanager.net` or `host $DNS.trafficmanager.net`.
- **The F1 plan can't be created in a region:** your subscription may have no Free quota there; use `--sku B1` (billed per hour, delete it the same day) or another paired region.
