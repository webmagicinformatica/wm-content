# Lab: Look up DNS names and measure latency to cloud regions from your computer

## Goal

Use the command line on your own computer to see the networking basics behind every cloud service: find your public IP address, look up DNS records, and measure how long it takes to reach the same service in regions near and far. You'll see why choosing a region close to your users matters.

## Where and cost

- **Where:** a terminal on your own computer (Terminal on macOS or Linux, PowerShell on Windows). No cloud account needed.
- **Time:** about 15 minutes.
- **Cost:** nothing.

## Before you start

Open a terminal. On Windows, open **PowerShell** and type `curl.exe` (not `curl`) wherever the steps say `curl`: in PowerShell, `curl` is a different command. `curl` and `nslookup` come with macOS, Windows 10 and 11, and most Linux distributions.

## 1. Your public IP address

1. Ask an AWS service which address your requests come from:

```bash
curl https://checkip.amazonaws.com
```

It prints one IPv4 address, such as `203.0.113.25`. This is the **public** address the internet sees, usually your router's or your provider's, not the private address your computer has on your home or office network (often `192.168.x.x` or `10.x.x.x`).

## 2. Look up DNS records

2. Look up the address of a website:

```bash
nslookup www.wikipedia.org
```

The first lines name the DNS **server** that answered (your router or your provider's resolver). Under **Non-authoritative answer** you see a canonical name (an alias, such as `dyna.wikimedia.org`) and one or more **Address** lines, IPv4 and IPv6. "Non-authoritative" means the answer came from your resolver (which may have cached it), not directly from the domain's own name servers. On Windows the alias appears as `Name: dyna.wikimedia.org` with `Aliases: www.wikipedia.org`.

3. Look up other record types:

```bash
nslookup -type=MX gmail.com
nslookup -type=NS amazonaws.com
```

`MX` records name the mail servers for a domain, with a preference number (lower is tried first). `NS` records name the domain's authoritative name servers. DNS is how every cloud service you'll use is found: a name such as `ec2.ap-south-1.amazonaws.com` turns into an IP address before any request is sent.

4. Look up the same name through a different resolver, for example Google Public DNS:

```bash
nslookup www.wikipedia.org 8.8.8.8
```

The addresses can differ from step 2. Large sites answer each resolver with servers near it: DNS is also how content delivery networks send you to a nearby copy.

## 3. Measure latency to regions

5. Measure the time to open a connection to the same AWS service in four regions. `time_connect` is the time from the start until the TCP connection is open, in seconds:

```bash
curl -s -o /dev/null -w "us-east-1      %{time_connect}\n" https://dynamodb.us-east-1.amazonaws.com
curl -s -o /dev/null -w "eu-west-1      %{time_connect}\n" https://dynamodb.eu-west-1.amazonaws.com
curl -s -o /dev/null -w "ap-south-1     %{time_connect}\n" https://dynamodb.ap-south-1.amazonaws.com
curl -s -o /dev/null -w "ap-southeast-2 %{time_connect}\n" https://dynamodb.ap-southeast-2.amazonaws.com
```

On Windows PowerShell, use `curl.exe` and replace `/dev/null` with `NUL`.

Each line prints a region and a number such as `0.045` (45 milliseconds). The regions are N. Virginia, Ireland, Mumbai and Sydney. The closest one to you has the lowest number; the farthest is often five to ten times slower. Run the four lines again: the numbers move a little, but the order stays the same.

6. Write down the region with the lowest latency from where you are. Light in fibre covers about 200 km per millisecond, and a connection needs a round trip, so distance sets a floor no provider can beat.

## 4. Optional: the route

7. Show the network hops to one region:

```bash
traceroute dynamodb.ap-south-1.amazonaws.com
```

On Windows, use `tracert dynamodb.ap-south-1.amazonaws.com`. On Linux, if `traceroute` isn't installed, use `tracepath dynamodb.ap-south-1.amazonaws.com` or install it (`sudo apt install traceroute`). Each line is a router on the way, with its delay. Lines with `* * *` are routers that don't answer this kind of probe; that's normal. Press **Ctrl+C** to stop it early.

## Check your work

- You know your public IP address and can tell it apart from a private one.
- You looked up `A`/`AAAA`, `MX` and `NS` records with `nslookup`.
- You measured connection times to four regions and found the nearest.

## Clean up

Nothing to clean up: you created no resources.

## Troubleshooting

- **`curl` prints an error about `-w` or `-s` on Windows.** You ran PowerShell's own `curl`. Type `curl.exe`.
- **Every `time_connect` is `0.000`.** The connection failed, for example because a proxy or firewall blocks it. Run the command without `-s -o /dev/null` to see the error, or try from another network.
- **`nslookup` says `timed out` or `server can't find`.** Your network blocks outside DNS servers (step 4) or the name is misspelt. Check the spelling and try without `8.8.8.8`.
