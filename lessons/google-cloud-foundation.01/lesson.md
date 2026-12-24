# Start here: what Google Cloud is and how you will learn it

Learning a cloud is like learning a new city: first the map and the money, then the neighbourhoods one at a time. This lesson gives you the map: what Google Cloud is, the route through the course, and how the labs stay cheap and safe.

## Google Cloud in one minute

**Google Cloud** is Google's public cloud: computing, storage, databases, networking, data analytics and AI services that you rent on demand and pay for as you use them. They run in Google's own data centres, connected by Google's private global network, the same one that carries Search and YouTube traffic.

You reach everything in three ways:

- the **Google Cloud console** in a browser;
- the **gcloud** command-line tool, ready to use in **Cloud Shell**, a free browser terminal;
- **APIs** and client libraries, which tools such as Terraform also use.

## Who uses it, and for what

- **Web and mobile back ends** on Cloud Run, Compute Engine and Google Kubernetes Engine (GKE).
- **Data platforms** with BigQuery, Cloud Storage and Pub/Sub.
- **Kubernetes** at scale, where GKE was the first managed Kubernetes service.
- **AI and agents**, on Gemini Enterprise Agent Platform and Gemini models.
- **Moving existing servers** to virtual machines on Compute Engine.

## The path through the course

The course follows the order you'd meet things in a real project:

1. **Start here**: how Google Cloud is organised, and your lab project.
2. **Billing**: billing accounts, budgets, pricing and quotas.
3. **Identity and access**: IAM roles, groups, service accounts and keyless access.
4. **Compute Engine**: virtual machines, disks, images and managed instance groups.
5. **Networking**: VPC networks, firewall rules, Cloud NAT, Cloud DNS and load balancing.
6. **Storage and databases**: Cloud Storage, Cloud SQL, Spanner, Firestore, Bigtable and BigQuery.
7. **Cloud Run and events**: containers, Cloud Build, Artifact Registry, Pub/Sub and Eventarc.
8. **GKE**: Autopilot and Standard clusters, and deploying apps.
9. **Operations and automation**: monitoring, logging, alerts and Terraform.
10. **Security and putting it together**: keys, secrets, Security Command Center, VPC Service Controls and a reference architecture.

## How the labs work

- You build **one lab project of your own**, step by step. Each lab adds to it, from a budget in the first lab to a final clean-up in the last.
- You work in **Cloud Shell**, so there's nothing to install.
- You set a **budget alert on day one**, so spending never surprises you.
- Every lab ends with a **Clean up** step. Most labs stay within the free tier or cost a few cents; the guide says when a lab costs more and for how long.
- New accounts usually get free trial credit, and many products have an always-free usage limit.

## How to study

Each section ends with a quiz of ten questions, and the labs build on each other, so do them in order.


For each lesson: **watch** the video, **read** the notes, **do** the lab, then **take** the section quiz. Type the commands rather than pasting them: you'll remember the flags.

## Where this leads

This course gives you the hands-on base for Google Cloud certifications: **Cloud Digital Leader** for the business view, **Associate Cloud Engineer** for day-to-day administration, and then the professional certifications, such as Professional Cloud Architect.

## Names change often

Google renames products regularly. This course uses the names in use in **December 2026**. For example, **Cloud Run functions** was once Cloud Functions, and **Gemini Enterprise Agent Platform** was once Vertex AI. If a screen looks different from the video, the notes and the official documentation are the source of truth.

## Keeping costs down

The biggest surprises come from resources left running: a VM, a GKE cluster, a reserved IP address or a load balancer. The last lab shows how deleting the whole lab project removes everything at once.

## Try it

1. Open the Google Cloud console and sign in.
2. Open Cloud Shell and run `gcloud --version`.
3. Look at the console's navigation menu and find Compute Engine, Cloud Storage and Billing.

Nothing to clean up yet: you haven't created anything.

## Key terms

- **Google Cloud console**: the web interface for Google Cloud.
- **gcloud**: the Google Cloud command-line tool.
- **Cloud Shell**: a free browser terminal with gcloud ready to use.
- **Free tier**: usage limits on some products that cost nothing each month.
