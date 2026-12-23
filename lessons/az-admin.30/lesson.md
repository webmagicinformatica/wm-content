# App Service custom domains, certificates and TLS

Your company's new website runs on **Azure App Service** at `contoso-web.azurewebsites.net`, but customers expect to type `www.contoso.com`, and the browser must show a padlock. To get there you map the custom domain, prove you own it, add a certificate and set the right TLS options.

## Default hostname and custom domains

Every app gets a **default hostname** under `azurewebsites.net`, with a certificate already in place. A **custom domain** is a name you own, such as `www.contoso.com`. Custom domains need the **Shared tier or higher** (not Free), and binding a certificate for HTTPS, including a free managed certificate, needs **Basic or higher**. In practice, plan for Basic.

## Mapping a domain

You add records at your DNS provider (for example **Azure DNS**), then add the domain to the app.

| Domain | Record | Points to |
|---|---|---|
| Subdomain, such as `www.contoso.com` | **CNAME** `www` | `<app>.azurewebsites.net` |
| Root (apex) domain, such as `contoso.com` | **A** `@` | The app's inbound IP address |
| Either | **TXT** `asuid.<subdomain>` or `asuid` | The app's **domain verification ID** |

The `asuid` TXT record proves that you own the domain: App Service checks that its value matches the app's custom domain verification ID. Root domains can't use a CNAME, which is why they use an A record. When the records exist, select **Add custom domain** on the app (or run `az webapp config hostname add`) and App Service validates them.

## Certificates

| Option | What it is |
|---|---|
| **App Service managed certificate** | Free, for subdomains and apex domains, renewed automatically, **not exportable** |
| **App Service certificate** | A certificate you buy through Azure, stored in Key Vault |
| **Import from Azure Key Vault** | Use a certificate your organisation already keeps in a vault |
| **Upload a PFX** | A certificate file with its private key and password |

The free managed certificate suits most sites. Choose Key Vault or a PFX when you need a wildcard certificate, an exportable one, or one from a specific certificate authority.

## TLS bindings

A **binding** links a certificate to a hostname. There are two types:

- **SNI SSL**: the browser sends the hostname during the TLS handshake, so many certificates share one IP address. This is the normal choice.
- **IP-based SSL**: the hostname gets a dedicated IP address. Use it only for old clients that don't support SNI. It can change the app's inbound IP address, so update any A record that points to it.

## TLS settings

- **HTTPS Only**: redirects every HTTP request to HTTPS. Turn it on.
- **Minimum TLS version**: **1.2** by default; **1.3** is supported. Raise it only when every client can follow.
- **End-to-end TLS**: encrypts traffic inside App Service between the front ends and the workers running your app; check which tiers support it.
- **Client certificates**: require callers to present a certificate (mutual TLS), for example for a partner API.

## Worked example

The `contoso-web` app runs on a Basic plan. In the `contoso.com` zone in Azure DNS you add a CNAME record `www` pointing to `contoso-web.azurewebsites.net`, and a TXT record `asuid.www` holding the app's verification ID. You add `www.contoso.com` to the app and it validates. You create a free managed certificate for it and bind it with SNI SSL. Finally you turn on **HTTPS Only** and leave the minimum TLS version at 1.2. A visitor typing `http://www.contoso.com` is redirected to HTTPS and sees a valid certificate.

## Try it

You need a domain you own and a Basic plan, which bills by the hour, so finish with the clean-up step.

1. Create the plan and app:
   ```bash
   az group create --name rg-az104-labs --location eastus
   az appservice plan create --resource-group rg-az104-labs --name plan-web --sku B1 --is-linux
   az webapp create --resource-group rg-az104-labs --plan plan-web \
     --name <unique-app-name> --runtime "NODE:22-lts"
   ```
2. Get the verification ID: `az webapp show --resource-group rg-az104-labs --name <unique-app-name> --query customDomainVerificationId -o tsv`.
3. At your DNS provider, add a CNAME `www` to the app's default hostname and a TXT `asuid.www` with the ID.
4. Add the domain and a managed certificate:
   ```bash
   az webapp config hostname add --resource-group rg-az104-labs \
     --webapp-name <unique-app-name> --hostname www.example.com
   az webapp config ssl create --resource-group rg-az104-labs \
     --name <unique-app-name> --hostname www.example.com
   ```
5. Bind it with SNI SSL: `az webapp config ssl bind --resource-group rg-az104-labs --name <unique-app-name> --certificate-thumbprint <thumbprint> --ssl-type SNI`.
6. Turn on HTTPS Only and set TLS 1.2: `az webapp update --resource-group rg-az104-labs --name <unique-app-name> --https-only true` and `az webapp config set --resource-group rg-az104-labs --name <unique-app-name> --min-tls-version 1.2`.
7. Clean up: `az group delete --name rg-az104-labs --yes --no-wait`, then remove the DNS records.

## Exam tips

- Custom domains need Shared or higher, not Free; TLS bindings and managed certificates need Basic or higher.
- A subdomain uses a CNAME; a root domain uses an A record; both need the `asuid` TXT record.
- The free managed certificate is renewed automatically but can't be exported.
- SNI SSL is the default binding; IP-based SSL gives a dedicated IP.
- HTTPS Only redirects HTTP; minimum TLS is 1.2 by default.

## Key terms

- **Custom domain**: a hostname you own, mapped to the app.
- **asuid record**: the TXT record that proves domain ownership.
- **Managed certificate**: a free certificate that App Service creates and renews.
- **TLS binding**: the link between a certificate and a hostname.
- **SNI**: Server Name Indication, the hostname sent during the TLS handshake.
