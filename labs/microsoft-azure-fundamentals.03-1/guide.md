# Lab: Host a web app on App Service (PaaS) and compare what you manage with a VM

## Goal

Feel the difference between IaaS and PaaS: create a web app on Azure App Service's Free tier in a few clicks, browse to it, look at the scaling and deployment features the platform gives you, and list what you'd have to manage yourself on a virtual machine instead.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal.
- **Time:** about 20 minutes.
- **Cost:** nothing. The **Free F1** App Service plan has no charge. Delete the app and plan at the end anyway.

## Before you start

You need `rg-az900-labs` and your region. Watch the lessons on IaaS, PaaS and SaaS in this section.

## Create the web app

1. In the portal search bar, type `App Services`, select **App Services**, then **+ Create** > **Web App**.
2. On the **Basics** tab, enter:
   - **Resource group:** `rg-az900-labs`
   - **Name:** a name such as `app-az900-<your initials><digits>`. With **Secure unique default hostname** on (the default), the address becomes `https://<name>-<random>.<region>.azurewebsites.net`.
   - **Publish:** **Code**
   - **Runtime stack:** the newest **Node LTS** listed (for example **Node 24 LTS**)
   - **Operating System:** **Linux**
   - **Region:** `<your-region>`
   - **Pricing plan:** create a new Linux plan named `plan-az900` and choose **Free F1** (select **Explore pricing plans** if needed).
   - On the **Monitor + secure** (or **Monitoring**) tab, set **Enable Application Insights** to **No**.
3. Select **Review + create**, then **Create**. When the deployment completes, select **Go to resource**.

## Browse to it

4. On **Overview**, select the **Default domain** link. A default App Service page opens over HTTPS: the platform already provides the web server, the runtime, a certificate for the `azurewebsites.net` address and the load balancer in front.

## See what the platform manages

5. Select **Settings > Scale up (App Service plan)**. Browse the tiers: **Basic** adds more CPU and memory, custom domains with your own certificates and manual scale-out; **Standard** and **Premium** add deployment slots and autoscale. Changing tier is one click; you don't rebuild anything. Don't change it now.
6. Select **Settings > Scale out (App Service plan)**. On Free F1, you can't add instances; on paid tiers you set an instance count or autoscale rules and the platform spreads traffic across them.
7. Select **Deployment > Deployment Center**. You can connect GitHub, Azure Repos or another source, and the platform builds and deploys your code. There's no operating system to sign in to.
8. Select **Settings > Environment variables** (or **Configuration**). App settings are injected into your app without editing files on a server.

## Compare IaaS, PaaS and SaaS

9. Copy this table into your notes and fill in who manages each layer (**you** or **Microsoft**) for each model. Think of an Azure virtual machine (you'll create one in a later lab) as the IaaS example.

   | Layer | IaaS (Azure VM) | PaaS (App Service) | SaaS (Microsoft 365) |
   |---|---|---|---|
   | Physical datacenter, hosts, network | | | |
   | Operating system and patches | | | |
   | Runtime (Node, .NET, Python) | | | |
   | Your application code | | | |
   | Your data, users and access | | | |

   Answer key: Microsoft always manages the physical layer. On IaaS you manage the OS, runtime, app and data; on PaaS you manage the app and data; on SaaS you manage only your data, users and access. Under the shared responsibility model, your data, identities and devices are always yours.

## Check your work

- The default domain opens the App Service default page over HTTPS.
- Your table matches the answer key.

## Clean up

10. Open **Resource groups** > `rg-az900-labs`, tick the web app, the `plan-az900` App Service plan and any Application Insights resource named after the app, and select **Delete**. Type `delete` to confirm. Keep the resource group.

## Troubleshooting

- **Free F1 isn't offered:** your subscription may have no Free quota in that region. Choose another region, or **Basic B1**, which is billed by the hour: delete it right after the lab.
- **The name is taken:** add more digits (with the unique default hostname off, the name must be unique across Azure).
- **The page shows an error for a minute:** the app is starting. Refresh after a minute.
