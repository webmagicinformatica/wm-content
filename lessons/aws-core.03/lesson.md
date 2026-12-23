# What cloud computing is: on-demand resources, pay-as-you-go and the six advantages of the cloud

Imagine a small online shop that sells most of its year's goods in one festival week. If it runs its own servers, it has to buy enough of them for that one busy week, wait weeks for them to arrive, and then watch them sit almost idle for the other fifty-one weeks. Cloud computing changes that deal.

## What cloud computing is

**Cloud computing** is the on-demand delivery of IT resources over the internet with **pay-as-you-go** pricing. Instead of buying, owning and maintaining physical data centres and servers, you use computing power, storage, databases and many other services from a cloud provider such as **Amazon Web Services (AWS)**, when you need them.

- **On demand**: you ask for a resource (a virtual server, a database, a storage bucket) and get it in minutes, through a web console or an API call.
- **Pay as you go**: you pay for what you use, often per second, per hour, per gigabyte or per request, and you stop paying when you delete the resource.
- **Over the internet**: the hardware lives in the provider's data centres; you reach it from anywhere.

## The six advantages of cloud computing

AWS describes six advantages. They are worth knowing by name, because questions about the value of the cloud are usually built on one of them.

| Advantage | What it means in practice |
|---|---|
| **Trade fixed expense for variable expense** | No big up-front purchase of servers and data centres (capital expense); you pay only for what you consume (variable, operating expense) |
| **Benefit from massive economies of scale** | A provider buying for hundreds of thousands of customers gets lower costs, which can be passed on as lower prices |
| **Stop guessing capacity** | Scale up or down in minutes as demand changes, instead of buying for a guessed peak |
| **Increase speed and agility** | New resources are minutes away, so trying an idea is cheap and fast |
| **Stop spending money running and maintaining data centres** | Spend effort on your customers and products, not on racking servers, power and cooling |
| **Go global in minutes** | Deploy in AWS Regions around the world, close to your users, with a few clicks |

## Speed of deployment and global reach

Two benefits come up again and again:

- **Speed of deployment.** Buying a physical server can take weeks: quotes, approval, delivery, installation. In the cloud a new server is ready in minutes, and you can delete it just as quickly. Experiments that would never get a hardware budget become cheap to try.
- **Global reach.** AWS runs Regions on several continents. You can serve customers in another country from infrastructure near them, without building or renting a data centre there.

## What AWS runs, and what you still own

Moving to the cloud doesn't hand over everything. AWS runs the physical data centres, the hardware, the network and the software that operates its services. You still decide what you build, who can access it, how your data is protected and how your resources are configured. This split is called the **shared responsibility model**, and it gets its own close look when we study security.

## Worked example: the festival week

Asha's shop expects ten times its normal traffic during one festival week.

- **On premises:** she buys servers for the peak. They cost the same all year, sit mostly idle, and if the peak is bigger than her guess, the site still slows down.
- **In the cloud:** she runs a small setup most of the year and adds capacity for the festival week only, then removes it. She pays for the extra servers for one week, and if the crowd is bigger than expected she adds more in minutes.

That single story shows four of the six advantages: variable expense, no capacity guessing, speed and agility, and no data centre to maintain.

## Try it

1. Open the AWS Management Console and look at the Region selector in the top bar. Count the Regions on offer.
2. Open the AWS Pricing Calculator in a browser and look up the price of a small virtual server per hour in two different Regions.
3. Note how long each step took. Nothing is created, so there is nothing to clean up.

## Exam tips

- Learn the six advantages by their exact names. A question about avoiding up-front hardware purchases points to **trade fixed expense for variable expense**.
- "Unpredictable demand" or "don't know how many servers we need" points to **stop guessing capacity**.
- "Launch in a new country quickly" points to **go global in minutes**; "lower prices because AWS is large" points to **economies of scale**.
- Pay-as-you-go does not mean free: you still pay for what you run, so delete what you don't need.

## Key terms

- **Cloud computing**: on-demand delivery of IT resources over the internet with pay-as-you-go pricing.
- **Capital expense (CapEx)**: money spent up front on physical assets such as servers.
- **Operating expense (OpEx)**: ongoing spending for what you use.
- **Economies of scale**: lower unit costs that come from operating at very large size.
- **Agility**: the ability to try, change and release things quickly.
