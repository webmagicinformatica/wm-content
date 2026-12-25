# Lab: Load-balance two VMs in an availability set, with an inbound NAT rule and session persistence

**Goal:** configure Azure Load Balancer the way the exam asks: a Standard public load balancer with a backend pool of two VMs in an availability set, a health probe and a load-balancing rule, an inbound NAT rule that reaches one VM's SSH port, and session persistence.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash). About 35 minutes. Two `Standard_B1s` VMs with their disks, the load balancer rules and a public IP cost about 7 US cents an hour together. Delete them the same day.

**Before you start:**

- You need `rg-az104-labs` in `eastus`. If `Standard_B1s` isn't available to you, use another small size from the first lab's list.
- Watch the lessons on Azure Load Balancer in this section.

## 1. Network, NSG and availability set

```bash
RG=rg-az104-labs
LOC=eastus
az network vnet create -g $RG -n vnet-lb -l $LOC --address-prefixes 10.50.0.0/16 --subnet-name web --subnet-prefixes 10.50.1.0/24
az network nsg create -g $RG -n nsg-lb -l $LOC
az network nsg rule create -g $RG --nsg-name nsg-lb -n allow-http --priority 100 --direction Inbound --access Allow \
  --protocol Tcp --destination-port-ranges 80 --source-address-prefixes Internet
MYIP=$(curl -s https://api.ipify.org)
az network nsg rule create -g $RG --nsg-name nsg-lb -n allow-ssh-cloudshell --priority 110 --direction Inbound --access Allow \
  --protocol Tcp --destination-port-ranges 22 --source-address-prefixes $MYIP
az network vnet subnet update -g $RG --vnet-name vnet-lb -n web --network-security-group nsg-lb
az vm availability-set create -g $RG -n avset-web -l $LOC --platform-fault-domain-count 2 --platform-update-domain-count 5
```

`MYIP` is Cloud Shell's outgoing address, so only Cloud Shell can reach SSH. The NSG rule allows port 22 on the VM: the load balancer's NAT rule translates the port, but the NSG still sees the original destination port 22.

## 2. Two VMs with a small web server

The VMs serve their own name with the Python web server that comes with Ubuntu, so they don't need internet access:

```bash
cat > web-init.yaml <<'YAML'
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
for N in 1 2; do
  az vm create -g $RG -n vm-web$N -l $LOC --image Ubuntu2404 --size Standard_B1s --availability-set avset-web \
    --vnet-name vnet-lb --subnet web --nsg "" --public-ip-address "" \
    --admin-username azureuser --generate-ssh-keys --custom-data web-init.yaml -o none
done
az vm get-instance-view -g $RG -n vm-web1 --query "instanceView.platformFaultDomain"
az vm get-instance-view -g $RG -n vm-web2 --query "instanceView.platformFaultDomain"
```

Expected: the two VMs report different fault domains (`0` and `1`): they don't share a rack, power or network switch.

## 3. Load balancer, probe and rule

```bash
az network public-ip create -g $RG -n pip-lb-web -l $LOC --sku Standard
az network lb create -g $RG -n lb-web -l $LOC --sku Standard --public-ip-address pip-lb-web \
  --frontend-ip-name fe-web --backend-pool-name pool-web
az network lb probe create -g $RG --lb-name lb-web -n probe-http --protocol Http --port 80 --path /
az network lb rule create -g $RG --lb-name lb-web -n rule-http --protocol Tcp --frontend-port 80 --backend-port 80 \
  --frontend-ip-name fe-web --backend-pool-name pool-web --probe-name probe-http
for N in 1 2; do
  IPC=$(az network nic show -g $RG -n vm-web${N}VMNic --query "ipConfigurations[0].name" -o tsv)
  az network nic ip-config address-pool add -g $RG --nic-name vm-web${N}VMNic --ip-config-name $IPC \
    --lb-name lb-web --address-pool pool-web -o none
done
LBIP=$(az network public-ip show -g $RG -n pip-lb-web --query ipAddress -o tsv)
for i in $(seq 1 8); do curl -s --max-time 5 http://$LBIP/; done
```

Expected (after a minute or two of boot time): a mix of `vm-web1` and `vm-web2`. The rule also gives the VMs outbound access through the load balancer's IP (outbound SNAT), unless you create it with `--disable-outbound-snat true`.

## 4. An inbound NAT rule for SSH to one VM

```bash
az network lb inbound-nat-rule create -g $RG --lb-name lb-web -n nat-ssh-web1 --protocol Tcp \
  --frontend-ip-name fe-web --frontend-port 50001 --backend-port 22
IPC=$(az network nic show -g $RG -n vm-web1VMNic --query "ipConfigurations[0].name" -o tsv)
az network nic ip-config inbound-nat-rule add -g $RG --nic-name vm-web1VMNic --ip-config-name $IPC \
  --lb-name lb-web --inbound-nat-rule nat-ssh-web1
ssh -o StrictHostKeyChecking=accept-new -p 50001 azureuser@$LBIP hostname
```

Expected: `vm-web1`. Port 50001 on the load balancer's address goes to port 22 on `vm-web1` only: a way to reach one backend VM without giving it a public IP (in production you'd prefer Azure Bastion).

## 5. Session persistence

```bash
az network lb rule update -g $RG --lb-name lb-web -n rule-http --load-distribution SourceIP
sleep 30
for i in $(seq 1 8); do curl -s --max-time 5 http://$LBIP/; done
```

Expected: all eight answers come from the same VM. With **Client IP** session persistence (`SourceIP`), the load balancer hashes only the source and destination IP addresses, so one client keeps reaching one VM. The default (`Default`, a five-tuple hash including ports) spreads new connections. Read the same setting in the portal: `lb-web` > **Load balancing rules** > `rule-http` > **Session persistence**.

## Check your work

- `curl` returned both VM names with default distribution, and only one with `SourceIP`.
- `ssh -p 50001` reached `vm-web1`.
- `az network lb show -g $RG -n lb-web --query "{probes:length(probes), rules:length(loadBalancingRules), nat:length(inboundNatRules)}"` returns 1, 1 and 1.

## Clean up

```bash
RG=rg-az104-labs
for N in 1 2; do az vm delete -g $RG -n vm-web$N --yes; done
for N in 1 2; do az network nic delete -g $RG -n vm-web${N}VMNic; done
az network lb delete -g $RG -n lb-web
az network public-ip delete -g $RG -n pip-lb-web
az disk list -g $RG --query "[?starts_with(name,'vm-web')].name" -o tsv | xargs -r -n1 az disk delete -g $RG --yes -n
az vm availability-set delete -g $RG -n avset-web
az network vnet delete -g $RG -n vnet-lb
az network nsg delete -g $RG -n nsg-lb
rm -f web-init.yaml
```

The NICs go before the load balancer: a load balancer can't be deleted while a NIC still uses its pool or NAT rule. Check with `az resource list -g $RG -o table`: no `vm-web`, `lb-web`, `pip-lb-web` or `avset-web` resources should be left. Keep `rg-az104-labs`.

## Troubleshooting

- **`curl` times out:** the VMs are still booting (wait two minutes), or the NSG isn't on the subnet.
- **`ssh` times out on port 50001:** Cloud Shell's outgoing IP changed (sessions can move); update the `allow-ssh-cloudshell` rule with `curl -s https://api.ipify.org`.
- **`ssh` asks for a password or says `Permission denied (publickey)`:** the VM was created from a different Cloud Shell session's key. Recreate the VM from this session, or use `az vm user update` to reset the key.
- **A NIC can't be deleted:** the VM delete hasn't finished; run the command again.
