# Networking basics: IP addresses, DNS, latency and bandwidth

You type a shop's web address into your phone and wait. Sometimes the page appears at once; sometimes it takes
seconds, and you give up and go elsewhere. What happens in those moments depends on four networking ideas: **IP
addresses**, **DNS**, **latency** and **bandwidth**. You don't need to configure networks to make good cloud decisions,
but you do need to know what these words mean and why they matter to customers.

## IP addresses

An **IP address** (Internet Protocol address) is the number that identifies a device or service on a network, much
like a postal address identifies a house. An IPv4 address looks like `203.0.113.10`; the newer IPv6 format is longer,
because the world ran short of IPv4 addresses.

- **Public IP addresses** are reachable from the internet. A website needs one so customers can reach it.
- **Private IP addresses** are used only inside a network, such as a company office or a private network in the cloud.
  Servers that should never be reached directly from the internet, such as databases, use private addresses.

## DNS: the internet's phone book

People remember names; computers use numbers. The **Domain Name System (DNS)** turns a name such as `example.com` into
the IP address of the server that hosts it. When you type a name, your device asks a DNS resolver, gets the address back
and then connects. Answers are cached for a while, so the lookup is usually very fast.

On Google Cloud, **Cloud DNS** is the managed DNS service: it publishes your domain names reliably, at scale, without
you running DNS servers.

## Latency

**Latency** is the time data takes to travel from one point to another, usually measured in **milliseconds** (ms).
Distance adds latency, because even light in a fibre cable takes time to travel; so does every hop through routers and
networks along the way. A user in Mumbai reaching a server in Mumbai sees low latency; the same user reaching a server
on another continent sees much more.

## Bandwidth

**Bandwidth** is how much data can travel per second, measured in megabits or gigabits per second. A video call or a
large file download needs high bandwidth.

Latency and bandwidth are different. Think of a motorway: **latency is how long the drive takes; bandwidth is how many
lanes there are**. A wide motorway doesn't make a long journey short, and a short road with one lane still causes a
queue at rush hour.

## Why leaders care

- **Customer experience**: slow pages and laggy apps lose customers and sales.
- **Where you run matters**: running close to users reduces latency. That is one reason cloud providers have regions
  around the world.
- **The network matters**: a fast, private network between locations keeps responses quick and reliable.
- **Cost and capacity**: moving large amounts of data needs enough bandwidth, and data transfer can have a cost.

## A worked example

A food-delivery app serves customers in one city, but its servers are on another continent.

| Problem | Networking idea | Fix |
|---|---|---|
| Every tap feels slow | High latency from distance | Run the app in a region near the city |
| Menu photos load slowly at dinner time | Not enough bandwidth for the peak | More capacity and caching close to users |
| Customers can't reach the new site | The DNS name points to the old address | Update the DNS record in Cloud DNS |
| The database is exposed | It has a public IP address | Give it a private address only |

## Try it

1. Open a terminal or a web-based DNS lookup tool (such as the Google Public DNS page at dns.google) and look up a
   website you use. Note the IP address returned.
2. Open gcping.com in your browser and look at the latency from your location to a few cloud regions. Notice how
   distance changes the numbers.

## Exam tips

- **DNS** translates names into IP addresses. If a question mentions "names to addresses", the answer is DNS.
- **Latency** is delay (time); **bandwidth** is capacity (volume per second). Don't swap them.
- Reducing latency for users usually means **running closer to them**.
- Public addresses are reachable from the internet; private addresses are internal only.

## Key terms

- **IP address**: the number that identifies a device or service on a network.
- **DNS**: the system that turns domain names into IP addresses.
- **Latency**: the time data takes to travel, in milliseconds.
- **Bandwidth**: the amount of data that can travel per second.
- **Cloud DNS**: Google Cloud's managed DNS service.
