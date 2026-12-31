"""Writes the three ShopKart capstone guides (wm-content labs/azure-foundation.capstone-shopkart-{1,2,3}/guide.html)."""
import html, sys
from pathlib import Path

ROOT = Path(sys.argv[1])  # wm-content checkout
APP = ROOT / "tools/lab-apps/shopkart"
IMAGE = "$ACR.azurecr.io/shopkart:1"  # built in part 2 with az acr build (owner, 31 Dec)


def code(text, lang="bash"):
    return f'<pre><code class="language-{lang}">{html.escape(text.rstrip(chr(10)) + chr(10), quote=False)}</code></pre>'


def f(name):
    return (APP / name).read_text()


DIAGRAM = """Shopper's browser
      |  HTTPS: https://shopkart-web.<random>.centralindia.azurecontainerapps.io
      v
+------------------- Container Apps environment env-shopkart (part 2) -------------------+
|  Ingress (HTTPS, public)  -->  container app shopkart-web (the ShopKart image)          |
|                                 runs as identity id-shopkart-web (part 1)               |
|                                 image pulled from registry acrshopkart<tag> (part 2)    |
|                                 logs --> Log Analytics workspace law-shopkart (part 2)  |
+------------------------------------|-----------------------|----------------------------+
                                     |                       |
      reads products and images      |                       |  writes one blob per order
                                     v                       v
          Storage account shopkartimg<tag> (part 1):  product-images (private)   orders (private)

          Key vault kv-shopkart-<tag> (part 1): secret order-signing-key
              --> read by Container Apps as id-shopkart-web, given to the app as ORDER_SIGNING_KEY,
                  used to sign every order receipt"""

COMPONENTS = [
    ("Resource group <code>rg-azlab-capstone</code>", "One folder for every ShopKart resource, tagged <code>app=shopkart</code>.",
     "Resources scatter; clean-up and cost reports miss things.", "Putting it in an existing group: one delete would no longer remove exactly ShopKart."),
    ("Storage account, containers <code>product-images</code> and <code>orders</code>", "Holds the catalogue (<code>products.json</code>), the product pictures and every order as a small JSON file.",
     "The shop has nothing to show and nowhere to keep orders.", "A database (Azure SQL, Cosmos DB): right for a real shop with queries and stock; Blob is enough for a few products and orders and costs paise."),
    ("Key vault, secret <code>order-signing-key</code>", "Keeps the key that signs each order receipt, so a receipt can be checked later and nobody can forge one.",
     "The key ends up in code or an app setting, readable by anyone who can read the app's configuration.", "An app setting or an env var typed into the app: simpler, but the value sits in plain sight and rotating it means redeploying."),
    ("User-assigned managed identity <code>id-shopkart-web</code>", "The app's own Microsoft Entra identity. It signs in to Storage and Key Vault with no password or key anywhere.",
     "You would need a storage account key or a connection string in the app: a secret that leaks and never expires.", "A system-assigned identity: it is created and deleted with the app, so you could not grant its roles before the app exists (we do that here, in part 1)."),
    ("Container registry <code>acrshopkart&lt;tag&gt;</code> (part 2)", "Builds the ShopKart image from the code you paste in Cloud Shell and stores it privately; the app pulls it as its identity.",
     "There is no image to run (Cloud Shell has no Docker to build one).", "A public registry such as Docker Hub: anyone could pull your image, and you would manage another account and its password."),
    ("Container Apps environment <code>env-shopkart</code> and workspace <code>law-shopkart</code> (part 2)", "The environment is the shared boundary (network, scaling, logs) the app runs in; the Log Analytics workspace keeps the app's logs so you can follow each request.",
     "No place to run the app, and no logs once a replica stops.", "Logs only in the live stream: they vanish with the replica, so you could not check an order after the fact."),
    ("Container Apps (part 2)", "Runs the ShopKart container with HTTPS, scales from 0 to 3 replicas and streams the logs.",
     "No running app and no URL.", "App Service (also fine for one web app, but no scale to zero), a VM (you patch and scale it yourself), AKS (a whole Kubernetes cluster for one small app)."),
]


def component_table():
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in COMPONENTS)
    return ("<table><thead><tr><th>Component</th><th>Why ShopKart needs it</th><th>Without it</th><th>Alternative, and why not here</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


SEED = """mkdir -p ~/shopkart-seed && cd ~/shopkart-seed
cat > products.json <<'EOF'
""" + f("seed/products.json") + """EOF
for p in "mug #e8833a ☕" "tee #3a7be8 👕" "cap #2e9e5b 🧢"; do
  set -- $p
  printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 140"><rect width="200" height="140" rx="12" fill="%s"/><text x="100" y="92" font-size="64" text-anchor="middle">%s</text></svg>\\n' $2 $3 > $1.svg
done
ls"""

P1 = f"""<p><strong>Where / cost:</strong> the Azure portal, plus Cloud Shell (Bash). About 20 minutes. A Standard LRS storage account and a Standard key vault bill per use: a few rupees at most, even if you keep them until the next part.</p>
<p><strong>Goal:</strong> understand what you are building across the three parts, then lay its foundation: a tagged resource group, private storage with the shop's catalogue, the receipt-signing secret in Key Vault, and one identity for the app with only the access it needs.</p>
<h2>What you are building: ShopKart</h2>
<p>ShopKart is a small online shop: a shopper opens its web address, browses three products, adds them to a cart and places an order. Each order is saved and gets a receipt code signed with a secret key. By the end of part 2 it runs on your subscription at its own HTTPS address; in part 3 you prove the design and delete it.</p>
<p>What you have at the end, and how one order flows through it:</p>
{code(DIAGRAM, "text")}
<ol><li>The browser opens the app's address. Container Apps ingress terminates HTTPS and sends the request to the <code>shopkart-web</code> container.</li><li>The app reads <code>products.json</code> and the pictures from the private <code>product-images</code> container, signing in to Storage as <code>id-shopkart-web</code>.</li><li>On <strong>Place order</strong>, the app signs the order with <code>order-signing-key</code> (which Container Apps fetched from Key Vault, also as <code>id-shopkart-web</code>) and writes it to <code>orders/&lt;id&gt;.json</code>.</li><li>Every request is a line in the app's log stream.</li></ol>
<table><thead><tr><th>Part</th><th>What it builds</th></tr></thead><tbody><tr><td>1 (this lab)</td><td>Resource group, storage with the catalogue, the secret, the identity and its roles</td></tr><tr><td>2</td><td>The Container Apps environment and the running ShopKart app; you shop on it and follow the order through every component</td></tr><tr><td>3</td><td>A fleet query, a last live check, the design review, and clean-up</td></tr></tbody></table>
<h3>Why each component</h3>
{component_table()}
<h2>1. Resource group</h2>
<ol><li>In the portal search bar, type <strong>Resource groups</strong> and open it. Select <strong>Create</strong>. On <strong>Basics</strong>: Subscription = your subscription, Resource group = <code>rg-azlab-capstone</code>, Region = <strong>(Asia Pacific) Central India</strong>. On the <strong>Tags</strong> tab add <code>app</code> = <code>shopkart</code> and <code>env</code> = <code>dev</code>. Select <strong>Review + create</strong>, then <strong>Create</strong>.</li></ol>
<h2>2. Private storage with the catalogue</h2>
<ol><li>Create a storage account: resource group <code>rg-azlab-capstone</code>, name <code>shopkartimg&lt;tag&gt;</code> (your tag from the setup lab), Central India, Primary service = <strong>Azure Blob Storage</strong>, Standard, LRS. On <strong>Advanced</strong>, anonymous blob access is already off and the minimum TLS version is already 1.2; tick <strong>Default to Microsoft Entra authorization in the Azure portal</strong>. Add the same two tags on <strong>Tags</strong>, then <strong>Review + create</strong>, <strong>Create</strong>.</li><li>On the account, <strong>Access control (IAM)</strong> &gt; <strong>Add role assignment</strong>: give yourself <strong>Storage Blob Data Contributor</strong>. Control-plane Owner is not enough to read or write blobs with your sign-in; this data role is.</li><li>Open <strong>Containers</strong> &gt; <strong>+ Container</strong>: create <code>product-images</code>, then <code>orders</code>. Both are private, because anonymous access is off for the whole account.</li></ol>
<p>In Cloud Shell, make the catalogue (three products and their pictures) and upload it with your Entra sign-in (no account key):</p>
{code(SEED)}
{code('''SA=shopkartimg$TAG
az storage blob upload-batch --account-name $SA --auth-mode login -d product-images -s ~/shopkart-seed -o none
az storage blob list --account-name $SA --auth-mode login -c product-images --query "[].name" -o tsv''')}
<p><strong>What you should see:</strong> <code>cap.svg</code>, <code>mug.svg</code>, <code>products.json</code> and <code>tee.svg</code>. If you get <em>AuthorizationPermissionMismatch</em>, your data role has not reached Storage yet: wait a minute and run it again.</p>
<h2>3. The receipt-signing secret in Key Vault</h2>
<ol><li>Create a key vault <code>kv-shopkart-&lt;tag&gt;</code> in <code>rg-azlab-capstone</code>. The region may default to East US: change it to <strong>Central India</strong>. Standard, soft delete retention 7 days, purge protection disabled. On <strong>Access configuration</strong>, keep the default permission model <strong>Azure role-based access control</strong>. Tags as above.</li><li>Give yourself <strong>Key Vault Secrets Officer</strong> on the vault (Access control (IAM)).</li></ol>
{code('''KV=kv-shopkart-$TAG
az keyvault secret set --vault-name $KV -n order-signing-key --value "$(openssl rand -hex 32)" --query id -o tsv''')}
<p>The value is generated and never printed; the output is the secret's address (its URI). Part 2 looks it up again, so you don't need to copy it.</p>
<h2>4. One identity, least privilege</h2>
<ol><li>Create a user-assigned managed identity <code>id-shopkart-web</code> in <code>rg-azlab-capstone</code>, Central India. It does not get the group's tags by itself: add <code>app</code> = <code>shopkart</code> and <code>env</code> = <code>dev</code> on its <strong>Tags</strong> tab so part 3's fleet query finds it.</li></ol>
<p>Now give it exactly what the app does, each at the smallest scope: read the catalogue, write orders, read the secret.</p>
{code('''PID=$(az identity show -g rg-azlab-capstone -n id-shopkart-web --query principalId -o tsv)
SAID=$(az storage account show -g rg-azlab-capstone -n $SA --query id -o tsv)
KVID=$(az keyvault show -n $KV --query id -o tsv)
az role assignment create --assignee-object-id $PID --assignee-principal-type ServicePrincipal \\
  --role "Storage Blob Data Reader" --scope $SAID/blobServices/default/containers/product-images -o none
az role assignment create --assignee-object-id $PID --assignee-principal-type ServicePrincipal \\
  --role "Storage Blob Data Contributor" --scope $SAID/blobServices/default/containers/orders -o none
az role assignment create --assignee-object-id $PID --assignee-principal-type ServicePrincipal \\
  --role "Key Vault Secrets User" --scope $KVID/secrets/order-signing-key -o none''')}
<p><em>Why these scopes:</em> the app can read pictures but not change them, can add orders but cannot touch the catalogue, and can read that one secret but no other secret in the vault, and cannot change it. A bug or a stolen token in the app can do no more than that. You can see the same assignments in the portal on each container's <strong>Access Control (IAM)</strong> &gt; <strong>Role assignments</strong>.</p>
<h2>5. Check your work</h2>
{code('''az resource list -g rg-azlab-capstone --query "[].{name:name, type:type}" -o table
az role assignment list --assignee $PID --all --query "[].{role:roleDefinitionName, scope:scope}" -o table''')}
<p><strong>What you should see:</strong> the storage account, the key vault and the identity; then three roles for the identity: Storage Blob Data Reader ending in <code>/containers/product-images</code>, Storage Blob Data Contributor ending in <code>/containers/orders</code>, and Key Vault Secrets User ending in <code>/secrets/order-signing-key</code>.</p>
<h2>6. Clean up</h2>
<p>Keep everything in <code>rg-azlab-capstone</code> for part 2. It all bills per use, a few rupees a day at most.</p>
"""

P2 = f"""<p><strong>Where / cost:</strong> Cloud Shell (Bash) and the Azure portal, plus your browser. About 25 minutes. The Basic container registry costs about ₹15 a day (deleted in part 3); Container Apps Consumption scales to zero when idle and its free monthly grant covers a lab like this; the Log Analytics workspace bills only for the few MB of logs. Expect under ₹40 if you finish part 3 the same day.</p>
<p><strong>Continue from</strong> Capstone lab, part 1: you need <code>rg-azlab-capstone</code> with the storage account and its catalogue, the key vault and <code>order-signing-key</code>, and <code>id-shopkart-web</code> with its three roles.</p>
<p><strong>Goal:</strong> build the ShopKart image, run it on Container Apps as <code>id-shopkart-web</code>, shop on it in your browser, and follow one order through every component: the log line, the order blob, the signed receipt and the secret reference.</p>
<h2>What this part adds</h2>
<p>The box at the top of part 1's diagram. A <strong>container registry</strong> <code>acrshopkart&lt;tag&gt;</code> builds the image from the code you paste and keeps it private. A <strong>Log Analytics workspace</strong> <code>law-shopkart</code> keeps the app's logs after a replica stops. The <strong>Container Apps environment</strong> <code>env-shopkart</code> is the shared boundary (network, scaling, logs) for apps that belong together, and the <strong>container app</strong> <code>shopkart-web</code> is ShopKart itself. Container Apps gives the app an HTTPS address, starts a replica when a request arrives and stops it when idle, and keeps every revision so a bad release can be rolled back. App Service would also run it, but never scales to zero; a VM would make you patch, scale and secure the machine; AKS is a whole Kubernetes cluster for one small app.</p>
<h2>1. Build the ShopKart image</h2>
<p>ShopKart is one Python file: a Flask web app with a product page, <code>/api/products</code>, <code>/api/orders</code> and <code>/healthz</code>. Note what is <em>not</em> in the code: no storage key and no secret value. The app signs in with <code>ManagedIdentityCredential</code> and reads the signing key from an env var that Container Apps fills from Key Vault.</p>
<p>Create the registry (Basic, admin user off: the app pulls with its identity, not a password):</p>
{code('''ACR=acrshopkart$TAG
az acr create -n $ACR -g rg-azlab-capstone -l centralindia --sku Basic --tags app=shopkart env=dev --query loginServer -o tsv''')}
<p>Make the app's files in Cloud Shell. Copy each box whole: it writes one file.</p>
{code("mkdir -p ~/shopkart && cd ~/shopkart" + chr(10) + "cat > app.py <<'EOF'" + chr(10) + f("app.py") + "EOF")}
{code("cat > Dockerfile <<'EOF'" + chr(10) + f("Dockerfile") + "EOF" + chr(10) + "cat > requirements.txt <<'EOF'" + chr(10) + f("requirements.txt") + "EOF" + chr(10) + "ls")}
<p>Build it in Azure (Cloud Shell has no Docker; the registry builds the image from these files and stores it):</p>
{code('''az acr build -r $ACR -t shopkart:1 . -o none && az acr repository show-tags -n $ACR --repository shopkart -o tsv''')}
<p><strong>What you should see:</strong> the build's steps stream past (installing the packages, then pushing the image); after a minute or two the last line is <code>1</code>, the image's tag. If the build fails with <em>TasksOperationsNotAllowed</em>, your subscription is on free credits, where Azure pauses registry builds: upgrade it to pay-as-you-go (your free credit stays) and run the build again.</p>
<p>Let the identity pull it, and nothing more:</p>
{code('''PID=$(az identity show -g rg-azlab-capstone -n id-shopkart-web --query principalId -o tsv)
az role assignment create --assignee-object-id $PID --assignee-principal-type ServicePrincipal \\
  --role AcrPull --scope $(az acr show -n $ACR --query id -o tsv) -o none''')}
<h2>2. The workspace and the environment</h2>
{code('''SA=shopkartimg$TAG; KV=kv-shopkart-$TAG; ACR=acrshopkart$TAG
az monitor log-analytics workspace create -g rg-azlab-capstone -n law-shopkart -l centralindia --tags app=shopkart env=dev -o none
LAW=$(az monitor log-analytics workspace show -g rg-azlab-capstone -n law-shopkart --query customerId -o tsv)
LAWKEY=$(az monitor log-analytics workspace get-shared-keys -g rg-azlab-capstone -n law-shopkart --query primarySharedKey -o tsv)
az containerapp env create -n env-shopkart -g rg-azlab-capstone -l centralindia \\
  --logs-destination log-analytics --logs-workspace-id $LAW --logs-workspace-key $LAWKEY \\
  --tags app=shopkart env=dev -o none''')}
<p>The environment takes 2 to 4 minutes. The workspace key stays in a shell variable and is never printed.</p>
<h2>3. Run ShopKart as the identity</h2>
{code(f'''ID=$(az identity show -g rg-azlab-capstone -n id-shopkart-web --query id -o tsv)
CID=$(az identity show -g rg-azlab-capstone -n id-shopkart-web --query clientId -o tsv)
SECRET=$(az keyvault secret show --vault-name $KV -n order-signing-key --query id -o tsv | sed 's|/[^/]*$||')
az containerapp create -n shopkart-web -g rg-azlab-capstone --environment env-shopkart \\
  --image {IMAGE} --registry-server $ACR.azurecr.io --registry-identity $ID \\
  --target-port 8000 --ingress external \\
  --cpu 0.25 --memory 0.5Gi --min-replicas 0 --max-replicas 3 \\
  --user-assigned $ID \\
  --secrets "order-signing-key=keyvaultref:$SECRET,identityref:$ID" \\
  --env-vars ORDER_SIGNING_KEY=secretref:order-signing-key AZURE_CLIENT_ID=$CID \\
             STORAGE_URL=https://$SA.blob.core.windows.net \\
  --tags app=shopkart env=dev --query properties.configuration.ingress.fqdn -o tsv''')}
<p>The last line printed is the app's address. What each setting does:</p>
<ul><li><code>--registry-identity</code>: the app pulls the image from your private registry as <code>id-shopkart-web</code> (its AcrPull role), with no registry password.</li><li><code>--user-assigned</code>: the app runs as <code>id-shopkart-web</code>, the identity that holds part 1's roles.</li><li><code>--secrets ... keyvaultref:...,identityref:...</code>: Container Apps fetches <code>order-signing-key</code> from Key Vault <em>as that identity</em> (its Key Vault Secrets User role) and keeps it as an app secret; <code>secretref:</code> hands it to the app as <code>ORDER_SIGNING_KEY</code>. The value never appears in your commands or the app's settings.</li><li><code>AZURE_CLIENT_ID</code>: tells the app which of its identities to sign in to Storage with.</li><li><code>--min-replicas 0</code>: no replica, and no compute bill, while nobody is shopping.</li></ul>
<p>In the portal, open <strong>Container Apps</strong> &gt; <code>shopkart-web</code> and look at <strong>Security</strong> &gt; <strong>Identity</strong> &gt; <strong>User assigned</strong> (<code>id-shopkart-web</code>), <strong>Security</strong> &gt; <strong>Secrets</strong> (<code>order-signing-key</code>, type Key Vault reference) and <strong>Application</strong> &gt; <strong>Revisions and replicas</strong> (one revision, running). If the revision fails with a Key Vault or image pull error, a role from part 1 or step 1 has not reached Azure yet: wait two minutes, then <strong>Restart</strong> the revision.</p>
<h2>4. Shop on it</h2>
{code('''URL=https://$(az containerapp show -n shopkart-web -g rg-azlab-capstone --query properties.configuration.ingress.fqdn -o tsv)
echo $URL''')}
<ol><li>Open that address in your browser (the first visit can take a few seconds while a replica starts from zero). <strong>What you should see:</strong> the ShopKart page with three products, Cloud mug ₹349, Deploy T-shirt ₹599 and Shipped cap ₹449, each with its picture. The pictures come from your private <code>product-images</code> container, read by the app as its identity.</li><li>Select <strong>Add to cart</strong> on the mug twice and on the cap once. <strong>What you should see:</strong> <em>Cart: 3</em> at the top, and the cart listing 2 × Cloud mug ₹698 and 1 × Shipped cap ₹449.</li><li>Select <strong>Place order</strong>. <strong>What you should see:</strong> <em>Order &lt;id&gt; placed: ₹1,147</em>, a 16-character receipt, and <em>saved as orders/&lt;id&gt;.json</em>. Note the order id.</li></ol>
<h2>5. Check every endpoint with curl</h2>
{code('''curl -s $URL/healthz; echo
curl -s $URL/api/products; echo
ORDER=$(curl -s -X POST $URL/api/orders -H "Content-Type: application/json" -d '{"items":[{"id":"tee","qty":1}]}')
echo $ORDER
OID=$(echo $ORDER | python3 -c "import json,sys; print(json.load(sys.stdin)['id'])")
curl -s $URL/api/orders/$OID; echo''')}
<p><strong>What you should see:</strong> <code>/healthz</code> says <code>"status":"ok"</code>, <code>"storage":"ok: 3 products read as identity &lt;the identity's client id&gt;"</code> and <code>"signing_key":"loaded from Key Vault (value not shown)"</code>; the products as JSON; a new order with <code>"total":599</code> and a receipt; and for that order <code>"receipt_valid":true</code>, which the app can only say because it holds the same key from Key Vault.</p>
<h2>6. Follow the order through each component</h2>
<p><strong>Storage: the orders are blobs.</strong></p>
{code('''az storage blob list --account-name $SA --auth-mode login -c orders --query "[].name" -o tsv
az storage blob download --account-name $SA --auth-mode login -c orders -n $OID.json -f /dev/stdout -o none''')}
<p>Two order files: the browser one and the curl one, and the curl order's full JSON. In the portal the same files are in the storage account under <strong>Containers</strong> &gt; <code>orders</code>.</p>
<p><strong>Logs: every request reached the app.</strong></p>
{code('''curl -s $URL/healthz > /dev/null
az containerapp logs show -n shopkart-web -g rg-azlab-capstone --type console --tail 20 --format text''')}
<p>Lines like <code>"GET /api/products HTTP/1.1" 200</code>, <code>"POST /api/orders HTTP/1.1" 201</code> and <code>order &lt;id&gt; saved to orders/&lt;id&gt;.json, total 599</code>. The command reads one running replica (the <code>curl</code> first makes sure one is up), so with several replicas you see that replica's share. The portal shows the live stream under <strong>Monitoring</strong> &gt; <strong>Log stream</strong>, and every replica's lines stay in <code>law-shopkart</code> under <strong>Monitoring</strong> &gt; <strong>Logs</strong>.</p>
<p><strong>Key Vault: the secret was read through the identity.</strong></p>
{code('''az containerapp show -n shopkart-web -g rg-azlab-capstone --query "properties.configuration.secrets" -o json''')}
<p>One secret, <code>order-signing-key</code>, with a <code>keyVaultUrl</code> and the identity's resource id: a reference, not a value. In the key vault, <strong>Monitoring</strong> &gt; <strong>Metrics</strong> &gt; <em>Total Service Api Hits</em> shows the reads.</p>
<p><strong>Storage stays private.</strong></p>
{code('''curl -s -o /dev/null -w "%{http_code}\\n" https://$SA.blob.core.windows.net/product-images/mug.svg''')}
<p><code>409</code> (<em>PublicAccessNotPermitted</em>): nobody reaches the pictures directly; only the app's identity can read them. In production you would also add a private endpoint and close the account's public network path.</p>
<h2>7. Check your work</h2>
{code('''curl -s $URL/healthz | grep -q '"status":"ok"' && echo "ShopKart is up at $URL"''')}
<p><strong>What you should see:</strong> <em>ShopKart is up at https://shopkart-web...azurecontainerapps.io</em>; the page works in your browser; at least two blobs in <code>orders</code>; and <code>receipt_valid: true</code> for your order.</p>
<h2>8. Clean up</h2>
<p>Keep everything for part 3. With no traffic the app scales to zero replicas within a few minutes.</p>
"""

P3 = f"""<p><strong>Where / cost:</strong> the Azure portal and Cloud Shell (Bash). About 20 minutes, most of it the design review. Nothing new is created, and at the end everything is deleted.</p>
<p><strong>Continue from</strong> Capstone lab, part 2: you need <code>rg-azlab-capstone</code> with the running <code>shopkart-web</code> app.</p>
<p><strong>Goal:</strong> prove what you built with a fleet query and a last live check, review the design against the five pillars, then delete everything and show that nothing is left.</p>
<h2>1. Inspect the fleet</h2>
<p>In the portal search bar, type <strong>Resource Graph Explorer</strong> and open it. Run:</p>
{code('''resources
| where tags.app == 'shopkart'
| project name, type, location, env = tostring(tags.env)''', "kusto")}
{code('''PID=$(az identity show -g rg-azlab-capstone -n id-shopkart-web --query principalId -o tsv)
az role assignment list --assignee $PID --all --query "[].{role:roleDefinitionName, scope:scope}" -o table''')}
<p><strong>What you should see:</strong> every ShopKart resource (the storage account, the key vault, the identity, the registry, the workspace, the environment and the app), all in Central India with env dev; then exactly four roles for the identity: reader on <code>product-images</code>, contributor on <code>orders</code>, secrets user on <code>order-signing-key</code> and AcrPull on the registry.</p>
<h2>2. A last live check: scale from zero</h2>
{code('''URL=https://$(az containerapp show -n shopkart-web -g rg-azlab-capstone --query properties.configuration.ingress.fqdn -o tsv)
az containerapp replica list -n shopkart-web -g rg-azlab-capstone --query "length(@)"
time curl -s $URL/healthz; echo
az containerapp replica list -n shopkart-web -g rg-azlab-capstone --query "length(@)"''')}
<p><strong>What you should see:</strong> <code>0</code> replicas if the app has been idle for a while; the health check answering <code>"status":"ok"</code> after a few seconds (a replica starting); then <code>1</code>. Open the address in your browser once more and place one order: the shop still works end to end.</p>
<h2>3. Design review: three ways and five pillars</h2>
<p>Open an editor with <code>code review.md</code> and write short answers. This is the part an architect is paid for.</p>
<ul><li><strong>Way one, VMs:</strong> using the Compute and Networking labs, how would you build ShopKart on a zone-spread scale set behind a Standard load balancer, with NAT Gateway and no public IPs on the VMs? What would you now patch yourself?</li><li><strong>Way three, Functions:</strong> which parts of ShopKart (picture thumbnails, order processing, a nightly sales summary) move to Functions with Event Grid and Service Bus, and which stay on Container Apps? Why?</li><li><strong>Reliability:</strong> what happens if a zone fails? What are your RPO and RTO for orders, and which setting of the storage account delivers them?</li><li><strong>Security:</strong> who can read <code>orders</code>, and how? Anyone can place an order without signing in, as often as they like: what would stop someone filling <code>orders</code> (sign-in, rate limits, a WAF)? What would you change before real customers' details went into an order?</li><li><strong>Cost:</strong> what does this cost per month at low traffic, and what idles to zero?</li><li><strong>Operational excellence:</strong> how do you roll back a bad release (revisions), and which alert wakes the on-call engineer (hint: <code>/healthz</code>)?</li><li><strong>Performance efficiency:</strong> where would a cache or Front Door help most?</li></ul>
<h2>4. Check your work</h2>
<p>The fleet query lists every ShopKart resource, the identity has exactly four roles, the app answered from zero replicas, and <code>review.md</code> has an answer under each of the seven points. Copy it somewhere outside Cloud Shell if you want to keep it.</p>
<h2>5. Clean up, and show that nothing is left</h2>
<p>Delete the group, then purge the vault (soft delete keeps it, and its name, for 7 days otherwise). The environment takes a while to delete, so wait for the group to be gone before you purge.</p>
<ol><li>In the portal search bar, type <strong>Resource groups</strong> and open it. Select <code>rg-azlab-capstone</code>.</li><li>Select <strong>Delete resource group</strong> in the top bar.</li><li>Type <code>rg-azlab-capstone</code> in the confirmation box, then select <strong>Delete</strong> (and <strong>Delete</strong> again if a second confirmation appears).</li><li>Watch the bell icon (<strong>Notifications</strong>) until it says the resource group was deleted.</li></ol>
<p>Or the same in Cloud Shell, which also works if your portal session timed out:</p>
{code('''az group delete --name rg-azlab-capstone --yes --no-wait
az group wait --name rg-azlab-capstone --deleted
for v in $(az keyvault list-deleted --query "[?starts_with(name,'kv-shopkart-')].name" -o tsv); do az keyvault purge -n $v; done''')}
<p>Now prove it (if Cloud Shell restarted, set <code>URL</code> again first: <code>echo $URL</code> must print the app's address, or the first check proves nothing):</p>
{code('''echo $URL
curl -s -m 10 -o /dev/null -w "%{http_code}\\n" $URL/healthz
az group list --query "[?starts_with(name, 'rg-azlab')].name" -o tsv
az keyvault list-deleted --query "[?starts_with(name,'kv-shopkart-')].name" -o tsv
rm -rf ~/shopkart-seed ~/shopkart''')}
<p><strong>What you should see:</strong> the app's address no longer answers (<code>000</code> or <code>404</code>), and the two lists print nothing. If a group is listed, delete it too. What is left by design: the Cloud Shell storage resource group if you chose storage (a few rupees a month), NetworkWatcherRG (free, created automatically with your first network), and the azlab-monthly budget. You can delete them once the course is done.</p>
"""

for n, body in ((1, P1), (2, P2), (3, P3)):
    (ROOT / f"labs/azure-foundation.capstone-shopkart-{n}/guide.html").write_text(body)
print("written")
