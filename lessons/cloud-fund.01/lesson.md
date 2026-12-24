# What cloud computing is: on-demand self-service and the five essential characteristics

Picture a small online shop that needs a new server before a big sale. In the old way, someone fills in a purchase order, waits weeks for the box to arrive, finds space and power for it, installs an operating system and hopes it is big enough. With cloud computing, the same person opens a web page, picks a size and has a running server a minute later. When the sale is over, they delete it and stop paying.

That difference is what cloud computing is about.

## What cloud computing is

**Cloud computing** means renting computing resources over the internet from a provider, when you need them, and paying for what you use, instead of buying and running your own. The resources can be servers, storage, databases, networks or complete software applications.

The company that owns and runs the hardware is the **cloud provider**. You are the **customer**. The applications and jobs you run are your **workloads**, and each thing you create, such as a virtual server or a storage bucket, is a **resource**.

## The five essential characteristics

The most widely used definition comes from the US National Institute of Standards and Technology (NIST), in a short paper called *SP 800-145, The NIST Definition of Cloud Computing*. It says a real cloud service has five essential characteristics.

| Characteristic | What it means | Everyday example |
|---|---|---|
| On-demand self-service | You get resources yourself, when you want them, without asking a person | A web form or an API call instead of a purchase order |
| Broad network access | You reach the service over the network from ordinary devices | Managing your servers from a laptop or a phone |
| Resource pooling | The provider serves many customers from shared pools of hardware, kept separate from each other | Thousands of customers on the same data centres, each seeing only their own resources |
| Rapid elasticity | Resources grow and shrink quickly, often automatically, to match demand | Ten servers during a sale, two the week after |
| Measured service | Use is metered, so you can see it and pay for it | A bill by the hour or by the gigabyte, like an electricity meter |

A useful way to remember the idea is the electricity grid. You don't build a power station to switch on a light. You plug in, use what you need, and pay for the units on the meter.

## What is not cloud, even though it is online

Not everything on the internet is cloud computing. Imagine renting a single server from a hosting company on a one-year contract. To make it bigger you open a support ticket and wait a few days. That service is online, but it lacks on-demand self-service and rapid elasticity, and you pay a fixed monthly fee rather than for what you use. It is hosting, not cloud.

The five characteristics give you a simple test. If a service is missing several of them, it is probably not a cloud service in the usual sense.

## The providers you will meet

Three large public cloud providers serve most of the market today:

- **Amazon Web Services (AWS)**
- **Microsoft Azure**
- **Google Cloud**

Many others exist, such as Oracle Cloud, IBM Cloud, Alibaba Cloud and regional providers in many countries. The ideas are the same everywhere; the names of the services differ.

A few more words come up again and again:

- **Region**: a geographic area where a provider has data centres, such as a region in Mumbai or in Frankfurt.
- **Service**: a product the provider offers, such as virtual machines, object storage or a managed database.

## A worked example

Asha runs a small travel website. Most of the year it needs one small server. In the two weeks before a holiday season, traffic grows ten times.

- **Owning servers**: she buys enough servers for the busiest day. They sit almost idle for the other fifty weeks.
- **Using the cloud**: she runs one small server most of the year and lets the provider add more during the busy weeks (rapid elasticity). She creates them herself from a console (on-demand self-service), checks them from her phone (broad network access), shares the provider's huge hardware pool with other customers (resource pooling) and pays only for the hours used (measured service).

Each of the five characteristics shows up in one ordinary story.

## Try it

No account is needed for this one.

1. Open the free account page of AWS, Azure or Google Cloud in your browser.
2. Find three services listed there, for example a virtual machine, a storage service and a database.
3. For each one, write down which of the five characteristics you can see in the description: can you create it yourself, is it billed by use, does it scale?
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Thinking "cloud" just means "on the internet". Self-service, elasticity and metered billing are what make it cloud.
- Confusing resource pooling with sharing your data. Customers share hardware, but each sees only their own resources.
- Assuming the cloud is always cheaper. It is cheaper when you use its flexibility; a server left running all year still costs money.
- Forgetting that elastic means both ways: shrinking after a peak saves as much as growing for it.

## Key terms

- **Cloud computing**: renting computing resources over the internet, on demand, paying for use.
- **Cloud provider**: the company that owns and runs the cloud, such as AWS, Microsoft Azure or Google Cloud.
- **Workload**: an application or job you run in the cloud.
- **Resource**: one thing you create, such as a virtual machine or a storage bucket.
- **NIST SP 800-145**: the short US standards paper that defines cloud computing and its five characteristics.
- **Rapid elasticity**: growing and shrinking resources quickly to match demand.
- **Measured service**: metered use that you can see and pay for.
