# Lab: Spread a web tier across availability zones behind a Standard Load Balancer

**Goal:** design for high availability inside one region: put two VMs in different availability zones behind a zone-redundant Standard Load Balancer with a health probe, then "lose" one zone and watch traffic move to the other.

**Where and cost:** your own Azure subscription: Azure Cloud Shell (Bash). About 35 minutes. Two `Standard_B1s` VMs, a Standard Load Balancer rule and a public IP with their disks cost about 7 US cents an hour together. Delete everything the same day.

**Before you start:** sign in as Owner or Contributor of the practice subscription and open Cloud Shell (Bash). Pick a region with availability zones (this lab uses `westeurope`). Watch the lessons on high availability in this section.

## 1. Network, NSG and load balancer

```bash
RG=rg-az305-ha
LOC=westeurope
az group create -n $RG -l $LOC
az network vnet create -g $RG -n vnet-az305-ha --address-prefixes 10.30.0.0/16 \
  --subnet-name web --subnet-prefixes 10.30.1.0/24
az network nsg create -g $RG -n nsg-web
az network nsg rule create -g $RG --nsg-name nsg-web -n allow-http --priority 100 --direction Inbound \
  --access Allow --protocol Tcp --destination-port-ranges 80 --source-address-prefixes Internet
az network vnet subnet update -g $RG --vnet-name vnet-az305-ha -n web --network-security-group nsg-web
az network public-ip create -g $RG -n pip-lb --sku Standard
az network lb create -g $RG -n lb-az305 --sku Standard --public-ip-address pip-lb \
  --frontend-ip-name fe --backend-pool-name web-pool
az network lb probe create -g $RG --lb-name lb-az305 -n http-probe --protocol Http --port 80 --path /
az network lb rule create -g $RG --lb-name lb-az305 -n http --protocol Tcp --frontend-port 80 --backend-port 80 \
  --frontend-ip-name fe --backend-pool-name web-pool --probe-name http-probe
az network public-ip show -g $RG -n pip-lb --query "{ip:ipAddress, zones:zones}" -o json
```

A Standard public IP in a region with zones is zone-redundant (`zones` lists 1, 2 and 3, or is empty and still zone-redundant by default), so the load balancer's frontend survives the loss of a zone. The NSG is required: Standard Load Balancer is secure by default and lets in nothing that an NSG doesn't allow.

## 2. Two web VMs in two zones

The VMs run a tiny web server that comes with Ubuntu (Python), so they need no internet access to install anything. Each page shows the VM's name.

```bash
cat > cloud-init.yaml <<'YAML'
#cloud-config
write_files:
  - path: /etc/systemd/system/web.service
    content: |
      [Unit]
      Description=Lab web server
      After=network-online.target
      [Service]
      WorkingDirectory=/var/www
      ExecStart=/usr/bin/python3 -m http.server 80
      Restart=always
      [Install]
      WantedBy=multi-user.target
runcmd:
  - mkdir -p /var/www
  - hostname > /var/www/index.html
  - systemctl daemon-reload
  - systemctl enable --now web.service
YAML
for Z in 1 2; do
  az vm create -g $RG -n vm-web-$Z --zone $Z --image Ubuntu2404 --size Standard_B1s \
    --vnet-name vnet-az305-ha --subnet web --nsg "" --public-ip-address "" \
    --admin-username azureuser --generate-ssh-keys --custom-data cloud-init.yaml -o none
  IPC=$(az network nic show -g $RG -n vm-web-${Z}VMNic --query "ipConfigurations[0].name" -o tsv)
  az network nic ip-config address-pool add -g $RG --nic-name vm-web-${Z}VMNic --ip-config-name $IPC \
    --lb-name lb-az305 --address-pool web-pool
done
az vm list -g $RG --query "[].{name:name, zone:zones[0]}" -o table
```

Expected: `vm-web-1` in zone 1 and `vm-web-2` in zone 2. If `B1s` isn't available in a zone, the error names the SKU; use `Standard_B2ats_v2` instead.

## 3. Test the load balancing

```bash
LBIP=$(az network public-ip show -g $RG -n pip-lb --query ipAddress -o tsv)
for i in $(seq 1 10); do curl -s --max-time 5 http://$LBIP/; done
```

Give the VMs two or three minutes to boot. Expected: a mix of `vm-web-1` and `vm-web-2`. The load balancer spreads new connections by a hash of the source and destination address and port, so each `curl` can land on either VM.

## 4. Lose a zone

Simulate a zone failure by stopping the VM in zone 1:

```bash
az vm stop -g $RG -n vm-web-1
sleep 30
for i in $(seq 1 10); do curl -s --max-time 5 http://$LBIP/; done
```

Expected: only `vm-web-2`. The health probe marked `vm-web-1` unhealthy and the load balancer stopped sending it traffic, with no change to the IP address clients use. In the portal, open `lb-az305` > **Monitoring > Insights** (or **Metrics** > **Health Probe Status**) to see the drop.

Start it again and check that traffic returns to both:

```bash
az vm start -g $RG -n vm-web-1
sleep 60
for i in $(seq 1 10); do curl -s --max-time 5 http://$LBIP/; done
```

## 5. Design notes

- Zonal VMs in two or more zones give a 99.99% VM SLA; an availability set (fault and update domains in one datacenter) gives 99.95%; a single VM with premium SSD gives 99.9%.
- For the web tier you'd normally use a **Virtual Machine Scale Set** with zones 1, 2 and 3, so lost instances are replaced and capacity can scale. For HTTP(S) with TLS offload and a web application firewall, use **Application Gateway** (regional) or **Front Door** (global) instead of a layer-4 load balancer.
- These VMs have no outbound internet access (new subnets are private by default, and the rule doesn't give outbound). If they needed it, add a NAT gateway or a load balancer outbound rule.

## Check your work

- `az network lb address-pool show -g $RG --lb-name lb-az305 -n web-pool --query "length(backendIPConfigurations)"` returns `2`.
- With both VMs running, responses alternate between `vm-web-1` and `vm-web-2`; with `vm-web-1` stopped, only `vm-web-2` answers.

## Clean up

```bash
az group delete -n rg-az305-ha --yes
rm -f cloud-init.yaml
```

## Troubleshooting

- **`curl` times out for both VMs:** the VMs are still booting, or the NSG isn't on the subnet. Check `az network vnet subnet show -g $RG --vnet-name vnet-az305-ha -n web --query networkSecurityGroup.id`.
- **Only one VM ever answers:** the other one's probe is failing. Check it's running (`az vm get-instance-view -g $RG -n vm-web-2 --query "instanceView.statuses[1].displayStatus"`) and wait a minute after boot.
- **`SkuNotAvailable` for a zone:** choose another VM size or region with zones.
