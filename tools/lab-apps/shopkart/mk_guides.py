"""Writes the three ShopKart capstone guides (wm-content labs/azure-foundation.capstone-shopkart-{1,2,3}/guide.html)."""
import html, sys
from pathlib import Path

ROOT = Path(sys.argv[1])  # wm-content checkout
APP = ROOT / "tools/lab-apps/shopkart"
# Part 2 deploys the code straight to App Service (a zip deploy from Cloud Shell): no registry and no image, so it
# works on free-credit, trial and student subscriptions, where Azure pauses registry builds (owner via parent, 31 Dec).


def code(text, lang="bash"):
    return f'<pre><code class="language-{lang}">{html.escape(text.rstrip(chr(10)) + chr(10), quote=False)}</code></pre>'


def f(name):
    return (APP / name).read_text()


DIAGRAM = """Shopper's browser
      |  HTTPS: https://app-shopkart-<tag>.azurewebsites.net
      v
+---------------- App Service plan plan-shopkart (Linux, B1) (part 2) -----------------+
|  web app app-shopkart-<tag>: ShopKart's Python code, deployed as a zip from Cloud Shell |
|                              runs as identity id-shopkart-web (part 1)                  |
|                              every request is a line in its log stream                  |
+------------------------------------|-----------------------|---------------------------+
                                     |                       |
      reads products and images      |                       |  writes one blob per order
                                     v                       v
          Storage account shopkartimg<tag> (part 1):  product-images (private)   orders (private)

          Key vault kv-shopkart-<tag> (part 1): secret order-signing-key
              --> read by App Service as id-shopkart-web (a Key Vault reference), given to the app as the
                  ORDER_SIGNING_KEY setting, used to sign every order receipt"""

COMPONENTS = [
    ("Resource group <code>rg-azlab-capstone</code>", "One folder for every ShopKart resource, tagged <code>app=shopkart</code>.",
     "Resources scatter; clean-up and cost reports miss things.", "Putting it in an existing group: one delete would no longer remove exactly ShopKart."),
    ("Storage account, containers <code>product-images</code> and <code>orders</code>", "Holds the catalogue (<code>products.json</code>), the product pictures and every order as a small JSON file.",
     "The shop has nothing to show and nowhere to keep orders.", "A database (Azure SQL, Cosmos DB): right for a real shop with queries and stock; Blob is enough for a few products and orders and costs paise."),
    ("Key vault, secret <code>order-signing-key</code>", "Keeps the key that signs each order receipt, so a receipt can be checked later and nobody can forge one.",
     "The key ends up in code or an app setting, readable by anyone who can read the app's configuration.", "An app setting or an env var typed into the app: simpler, but the value sits in plain sight and rotating it means redeploying."),
    ("User-assigned managed identity <code>id-shopkart-web</code>", "The app's own Microsoft Entra identity. It signs in to Storage and Key Vault with no password or key anywhere.",
     "You would need a storage account key or a connection string in the app: a secret that leaks and never expires.", "A system-assigned identity: it is created and deleted with the app, so you could not grant its roles before the app exists (we do that here, in part 1)."),
    ("App Service plan <code>plan-shopkart</code> (part 2)", "The Linux machine (one Basic B1 instance) the web app runs on. You pay for the plan while it exists, not per app or per request.",
     "There is nowhere to run the code.", "The Free F1 plan: costs nothing, but has a daily CPU limit and cannot scale out, so part 3's scale-out check would not work."),
    ("Web app <code>app-shopkart-&lt;tag&gt;</code> (part 2)", "Runs ShopKart's Python code at an HTTPS address. When you deploy a zip of the code it installs the packages, starts the app, restarts it if it crashes and streams its logs. You deploy code, not a container image: no registry and no Docker.",
     "No running app and no address.", "Container Apps: needs a container image, which needs a registry build, and Azure pauses registry builds on free-credit subscriptions. A VM: you patch, scale and secure the machine yourself. AKS: a whole Kubernetes cluster for one small app."),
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
<ol><li>The browser opens the app's address. App Service terminates HTTPS and passes the request to the ShopKart app in <code>app-shopkart-&lt;tag&gt;</code>.</li><li>The app reads <code>products.json</code> and the pictures from the private <code>product-images</code> container, signing in to Storage as <code>id-shopkart-web</code>.</li><li>On <strong>Place order</strong>, the app signs the order with <code>order-signing-key</code> (which App Service fetched from Key Vault, also as <code>id-shopkart-web</code>) and writes it to <code>orders/&lt;id&gt;.json</code>.</li><li>Every request is a line in the app's log stream.</li></ol>
<table><thead><tr><th>Part</th><th>What it builds</th></tr></thead><tbody><tr><td>1 (this lab)</td><td>Resource group, storage with the catalogue, the secret, the identity and its roles</td></tr><tr><td>2</td><td>The App Service plan and the web app running ShopKart's code; you shop on it and follow the order through every component</td></tr><tr><td>3</td><td>A fleet query, a live check on two instances, the design review, and clean-up</td></tr></tbody></table>
<h3>Why each component</h3>
{component_table()}
<p>Every Cloud Shell box below uses <code>$TAG</code> from the setup lab. If <code>echo $TAG</code> prints nothing (Cloud Shell restarted), set it again first: <code>export TAG=&lt;your tag&gt;</code>.</p>
<h2>1. Resource group</h2>
<ol><li>In the portal search bar, type <strong>Resource groups</strong> and open it. Select <strong>Create</strong>. On <strong>Basics</strong>: Subscription = your subscription, Resource group = <code>rg-azlab-capstone</code>, Region = <strong>(Asia Pacific) Central India</strong>. On the <strong>Tags</strong> tab add <code>app</code> = <code>shopkart</code> and <code>env</code> = <code>dev</code>. Select <strong>Review + create</strong>, then <strong>Create</strong>.</li></ol>
<h2>2. Private storage with the catalogue</h2>
<ol><li>Create a storage account: resource group <code>rg-azlab-capstone</code>, name <code>shopkartimg&lt;tag&gt;</code> (your tag from the setup lab), Central India, Primary service = <strong>Azure Blob Storage or Azure Data Lake Storage</strong>, Performance = <strong>Standard</strong>, Redundancy = <strong>Locally-redundant storage (LRS)</strong> (the default is geo-redundant: change it). On <strong>Security</strong>: keep <strong>Require secure transfer</strong> ticked, keep <strong>Allow enabling anonymous access on individual containers</strong> unticked, tick <strong>Default to Microsoft Entra authorization in the Azure portal</strong>, Minimum TLS version = <strong>Version 1.2</strong>. Add the same two tags on <strong>Tags</strong>, then <strong>Review + create</strong>, <strong>Create</strong>.</li><li>On the account, <strong>Access control (IAM)</strong> &gt; <strong>Add role assignment</strong>: give yourself <strong>Storage Blob Data Contributor</strong>. Control-plane Owner is not enough to read or write blobs with your sign-in; this data role is.</li><li>Open <strong>Containers</strong> &gt; <strong>+ Add container</strong>: create <code>product-images</code>, then <code>orders</code>. Both are private, because anonymous access is off for the whole account.</li></ol>
<p>In Cloud Shell, make the catalogue (three products and their pictures) and upload it with your Entra sign-in (no account key):</p>
{code(SEED)}
{code('''SA=shopkartimg$TAG
az storage blob upload-batch --account-name $SA --auth-mode login -d product-images -s ~/shopkart-seed -o none
az storage blob list --account-name $SA --auth-mode login -c product-images --query "[].name" -o tsv''')}
<p><strong>What you should see:</strong> <code>cap.svg</code>, <code>mug.svg</code>, <code>products.json</code> and <code>tee.svg</code>. If you get <em>AuthorizationPermissionMismatch</em>, your data role has not reached Storage yet: wait a minute and run it again.</p>
<h2>3. The receipt-signing secret in Key Vault</h2>
<ol><li>Create a key vault <code>kv-shopkart-&lt;tag&gt;</code> in <code>rg-azlab-capstone</code>. The region may default to East US: change it to <strong>Central India</strong>. Standard, soft delete retention 7 days, purge protection disabled. On <strong>Access configuration</strong>, keep the default permission model <strong>Azure role-based access control</strong>. Tags as above. If the name is taken, an earlier lab's vault with the same name is still soft-deleted: open <strong>Key vaults</strong> &gt; <strong>Manage deleted vaults</strong>, select it, <strong>Purge</strong>, then create this one.</li><li>Give yourself <strong>Key Vault Secrets Officer</strong> on the vault (Access control (IAM)).</li></ol>
{code('''KV=kv-shopkart-$TAG
az keyvault secret set --vault-name $KV -n order-signing-key --value "$(openssl rand -hex 32)" --query id -o tsv''')}
<p>The value is generated and never printed; the output is the secret's address (its URI). Part 2 looks it up again, so you don't need to copy it. If you get <em>Forbidden</em>, your new role has not reached the vault yet: wait a few minutes and run it again.</p>
<h2>4. One identity, least privilege</h2>
<ol><li>Create a user-assigned managed identity <code>id-shopkart-web</code> in <code>rg-azlab-capstone</code>. The region defaults to <strong>(US) East US</strong>: change it to <strong>Central India</strong>. Leave <strong>Isolation scope</strong> at <strong>None</strong>. It does not get the group's tags by itself: add <code>app</code> = <code>shopkart</code> and <code>env</code> = <code>dev</code> on its <strong>Tags</strong> tab so part 3's fleet query finds it.</li></ol>
<p>Now give it exactly what the app does, each at the smallest scope: read the catalogue, write orders, read the secret.</p>
{code('''SA=shopkartimg$TAG; KV=kv-shopkart-$TAG
PID=$(az identity show -g rg-azlab-capstone -n id-shopkart-web --query principalId -o tsv)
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
{code('''az resource list -g rg-azlab-capstone --query "[].{name:name, kind:type}" -o table
az role assignment list --assignee $PID --all --query "[].[roleDefinitionName, scope]" -o tsv | awk -F'\\t' '{n=split($2,s,"/"); print $1"  ->  "s[n-1]"/"s[n]}\'''')}
<p><strong>What you should see:</strong> the storage account, the key vault and the identity, each with its type; then three roles for the identity, each with the end of its scope (the full scope starts with your subscription id, so the second line prints only its last two parts): <code>Storage Blob Data Reader  -&gt;  containers/product-images</code>, <code>Storage Blob Data Contributor  -&gt;  containers/orders</code> and <code>Key Vault Secrets User  -&gt;  secrets/order-signing-key</code>.</p>
<h2>6. Clean up</h2>
<p>Keep everything in <code>rg-azlab-capstone</code> for part 2. It all bills per use, a few rupees a day at most.</p>
"""

P2 = f"""<p><strong>Where / cost:</strong> Cloud Shell (Bash) and the Azure portal, plus your browser. About 25 minutes. The Basic B1 App Service plan bills about ₹1.7 an hour while it exists, idle or not; storage and Key Vault cost paise. Expect under ₹15 if you finish part 3 the same day. It works on free-credit, trial and student subscriptions: there is no container registry or image to build.</p>
<p><strong>Continue from</strong> Capstone lab, part 1: you need <code>rg-azlab-capstone</code> with the storage account and its catalogue, the key vault and <code>order-signing-key</code>, and <code>id-shopkart-web</code> with its three roles.</p>
<p><strong>Goal:</strong> deploy ShopKart's code to App Service, running as <code>id-shopkart-web</code>, shop on it in your browser, and follow one order through every component: the log line, the order blob, the signed receipt and the Key Vault reference.</p>
<h2>What this part adds</h2>
<p>The box at the top of part 1's diagram. An <strong>App Service plan</strong> <code>plan-shopkart</code> is the Linux machine the app runs on (Basic B1, one instance). A <strong>web app</strong> <code>app-shopkart-&lt;tag&gt;</code> is ShopKart itself: you hand App Service a zip of the Python code, it installs the packages, starts the app at an HTTPS address and keeps it running. You never build an image or look after a server. Container Apps would also run ShopKart, but it needs a container image, and Azure pauses registry builds on free-credit subscriptions; a VM would make you patch, scale and secure the machine; AKS is a whole Kubernetes cluster for one small app.</p>
<h2>1. The code</h2>
<p>ShopKart is one Python file, a Flask web app with a product page, <code>/api/products</code>, <code>/api/orders</code> and <code>/healthz</code>, plus the list of packages it needs. Note what is <em>not</em> in the code: no storage key and no secret value. The app signs in with <code>ManagedIdentityCredential</code> and reads the signing key from a setting that App Service fills from Key Vault.</p>
<p>Make the files in Cloud Shell. Copy each box whole: it writes one file.</p>
{code("mkdir -p ~/shopkart && cd ~/shopkart" + chr(10) + "cat > app.py <<'EOF'" + chr(10) + f("app.py") + "EOF")}
{code("cat > requirements.txt <<'EOF'" + chr(10) + f("requirements.txt") + "EOF" + chr(10) + "python3 -m zipfile -c ~/shopkart.zip app.py requirements.txt && python3 -m zipfile -l ~/shopkart.zip")}
<p><strong>What you should see:</strong> <code>app.py</code> and <code>requirements.txt</code> listed in <code>shopkart.zip</code>. That zip is everything you deploy.</p>
<h2>2. The plan and the web app, running as the identity</h2>
{code('''SA=shopkartimg$TAG; KV=kv-shopkart-$TAG; APP=app-shopkart-$TAG
ID=$(az identity show -g rg-azlab-capstone -n id-shopkart-web --query id -o tsv)
az appservice plan create -g rg-azlab-capstone -n plan-shopkart -l centralindia --is-linux --sku B1 \\
  --tags app=shopkart env=dev -o none
az webapp create -g rg-azlab-capstone -p plan-shopkart -n $APP --runtime "PYTHON:3.12" \\
  --assign-identity $ID --tags app=shopkart env=dev --query defaultHostName -o tsv''')}
<p>The last line is the app's address. <code>--assign-identity</code> attaches <code>id-shopkart-web</code>, the identity that holds part 1's roles. If the plan fails with a quota message (some trial subscriptions have no Basic quota in a region), run the plan command again with <code>-l southindia</code> (the app follows its plan; storage and Key Vault stay where they are) or with <code>--sku F1</code> (the free plan runs the shop the same way, but part 3's scale-out check is skipped), then the <code>az webapp create</code> line again. If the web app name is taken, add a letter to <code>APP</code> and run <code>az webapp create</code> again; later steps find the app by its group, so the new name just works.</p>
<h2>3. Settings: the secret, the storage address, the start command</h2>
{code('''SA=shopkartimg$TAG; KV=kv-shopkart-$TAG; APP=$(az webapp list -g rg-azlab-capstone --query "[0].name" -o tsv)
ID=$(az identity show -g rg-azlab-capstone -n id-shopkart-web --query id -o tsv)
CID=$(az identity show -g rg-azlab-capstone -n id-shopkart-web --query clientId -o tsv)
SECRET=$(az keyvault secret show --vault-name $KV -n order-signing-key --query id -o tsv | sed 's|/[^/]*$||')
az webapp update -g rg-azlab-capstone -n $APP --set keyVaultReferenceIdentity=$ID -o none
az webapp update -g rg-azlab-capstone -n $APP --https-only true -o none
az webapp config appsettings set -g rg-azlab-capstone -n $APP -o none --settings \\
  "ORDER_SIGNING_KEY=@Microsoft.KeyVault(SecretUri=$SECRET)" AZURE_CLIENT_ID=$CID \\
  STORAGE_URL=https://$SA.blob.core.windows.net SCM_DO_BUILD_DURING_DEPLOYMENT=true
az webapp config set -g rg-azlab-capstone -n $APP -o none \\
  --startup-file "gunicorn --bind=0.0.0.0 --timeout 600 --access-logfile - --error-logfile - app:app"
az webapp log config -g rg-azlab-capstone -n $APP --docker-container-logging filesystem -o none''')}
<p>What each setting does:</p>
<ul><li><code>keyVaultReferenceIdentity</code>: App Service reads Key Vault references <em>as <code>id-shopkart-web</code></em>, through its Key Vault Secrets User role on that one secret.</li><li><code>ORDER_SIGNING_KEY=@Microsoft.KeyVault(SecretUri=...)</code>: a Key Vault reference, not a value. App Service fetches the secret and gives the app its value as <code>ORDER_SIGNING_KEY</code>; the value never appears in your commands or the app's settings. With no version in the address, it follows the latest version.</li><li><code>AZURE_CLIENT_ID</code>: tells the app which identity to sign in to Storage with.</li><li><code>SCM_DO_BUILD_DURING_DEPLOYMENT=true</code>: when you deploy the zip, App Service installs <code>requirements.txt</code> for you.</li><li><code>--https-only</code>: plain HTTP is redirected to HTTPS.</li><li>The start command runs the app with gunicorn, a production web server, and writes each request to the log; <code>log config</code> keeps that log so you can stream it.</li></ul>
<h2>4. Deploy the code</h2>
{code('''SA=shopkartimg$TAG; KV=kv-shopkart-$TAG; APP=$(az webapp list -g rg-azlab-capstone --query "[0].name" -o tsv)
az webapp deploy -g rg-azlab-capstone -n $APP --src-path ~/shopkart.zip --type zip''')}
<p>The first line sets the names again, in case Cloud Shell restarted (it does after 20 idle minutes). The deploy takes 2 to 4 minutes: App Service unpacks the zip, installs the packages, then starts the app. <strong>What you should see:</strong> the command finishes without an error, reporting that the deployment succeeded.</p>
<p>In the portal, open <strong>App Services</strong> &gt; <code>app-shopkart-&lt;tag&gt;</code> and look at <strong>Settings</strong> &gt; <strong>Identity</strong> &gt; <strong>User assigned</strong> (<code>id-shopkart-web</code>), <strong>Settings</strong> &gt; <strong>Environment variables</strong> (<code>ORDER_SIGNING_KEY</code>, source <strong>Key vault</strong> with a green tick; <code>WEBSITE_HTTPLOGGING_RETENTION_DAYS</code> is there too, added by the log setting) and <strong>Deployment</strong> &gt; <strong>Deployment Center</strong> &gt; <strong>Logs</strong> (your deployment, succeeded). The same check in Cloud Shell:</p>
{code('''az rest --method get --query properties.status -o tsv --url \\
  "https://management.azure.com$(az webapp show -g rg-azlab-capstone -n $APP --query id -o tsv)/config/configreferences/appsettings/ORDER_SIGNING_KEY?api-version=2022-03-01"''')}
<p><strong>What you should see:</strong> <code>Resolved</code>. If it shows anything else (<em>Initialized</em> can show for a moment; <em>AccessToKeyVaultDenied</em> means the role) or the portal shows a red cross, a role from part 1 has not reached Azure yet: wait a few minutes, then run <code>az webapp restart -g rg-azlab-capstone -n $APP</code> and check again.</p>
<h2>5. Shop on it</h2>
{code('''SA=shopkartimg$TAG; KV=kv-shopkart-$TAG; APP=$(az webapp list -g rg-azlab-capstone --query "[0].name" -o tsv)
URL=https://$(az webapp show -g rg-azlab-capstone -n $APP --query defaultHostName -o tsv)
echo $URL''')}
<p>If Cloud Shell restarts later in this lab, run this box again before you go on.</p>
<ol><li>Open that address in your browser (the first visit can take a few seconds while the app starts). <strong>What you should see:</strong> the ShopKart page with three products, Cloud mug ₹349, Deploy T-shirt ₹599 and Shipped cap ₹449, each with its picture. The pictures come from your private <code>product-images</code> container, read by the app as its identity.</li><li>Select <strong>Add to cart</strong> on the mug twice and on the cap once. <strong>What you should see:</strong> <em>Cart: 3</em> at the top, and the cart listing 2 × Cloud mug ₹698 and 1 × Shipped cap ₹449.</li><li>Select <strong>Place order</strong>. <strong>What you should see:</strong> <em>Order &lt;id&gt; placed: ₹1,147</em>, a 16-character receipt, and <em>saved as orders/&lt;id&gt;.json</em>. Note the order id.</li></ol>
<h2>6. Check every endpoint with curl</h2>
{code('''curl -s $URL/healthz; echo
curl -s $URL/api/products; echo
ORDER=$(curl -s -X POST $URL/api/orders -H "Content-Type: application/json" -d '{"items":[{"id":"tee","qty":1}]}')
echo $ORDER
OID=$(echo $ORDER | python3 -c "import json,sys; print(json.load(sys.stdin)['id'])")
curl -s $URL/api/orders/$OID; echo''')}
<p><strong>What you should see:</strong> <code>/healthz</code> says <code>"status":"ok"</code>, <code>"storage":"ok: 3 products read as identity &lt;the identity's client id&gt;"</code>, <code>"signing_key":"loaded from Key Vault (value not shown)"</code> and the <code>instance</code> that answered; the products as JSON; a new order with <code>"total":599</code> and a receipt; and for that order <code>"receipt_valid":true</code>, which the app can only say because it holds the same key from Key Vault.</p>
<h2>7. Follow the order through each component</h2>
<p><strong>Storage: the orders are blobs.</strong></p>
{code('''az storage blob list --account-name $SA --auth-mode login -c orders --query "[].name" -o tsv
NEWEST=$(az storage blob list --account-name $SA --auth-mode login -c orders --query "sort_by(@, &properties.lastModified)[-1].name" -o tsv)
az storage blob download --account-name $SA --auth-mode login -c orders -n $NEWEST -f ~/order.json -o none && cat ~/order.json; echo''')}
<p>Two order files, the browser one and the curl one, then the newest order's full JSON (the curl one). In the portal the same files are in the storage account under <strong>Containers</strong> &gt; <code>orders</code>.</p>
<p><strong>Logs: every request reached the app.</strong> Stream the log for 40 seconds and send two requests while it runs:</p>
{code('''timeout 40 az webapp log tail -g rg-azlab-capstone -n $APP &
sleep 15; curl -s $URL/api/products > /dev/null
curl -s -X POST $URL/api/orders -H "Content-Type: application/json" -d '{"items":[{"id":"cap","qty":1}]}'; echo
wait''')}
<p>Lines like <code>"GET /api/products HTTP/1.1" 200</code>, <code>"POST /api/orders HTTP/1.1" 201</code> and <code>order &lt;id&gt; saved to orders/&lt;id&gt;.json, total 449</code>. The portal shows the same under <strong>Monitoring</strong> &gt; <strong>Log stream</strong>, in a table (Timestamp, Type, Level, Container, Message) when <strong>Try our preview experience</strong> is on.</p>
<p><strong>Key Vault: the app's setting is a reference, not the secret.</strong></p>
{code('''az webapp config appsettings list -g rg-azlab-capstone -n $APP --query "[?name=='ORDER_SIGNING_KEY'].value" -o tsv''')}
<p><code>@Microsoft.KeyVault(SecretUri=https://kv-shopkart-&lt;tag&gt;.vault.azure.net/secrets/order-signing-key)</code>: anyone who can read the app's configuration sees only where the secret lives. The value reached the app through the identity, which is why <code>/healthz</code> says <em>loaded from Key Vault</em>. In the key vault, <strong>Monitoring</strong> &gt; <strong>Metrics</strong> &gt; <em>Total Service Api Hits</em> shows the reads.</p>
<p><strong>Storage stays private.</strong></p>
{code('''curl -s -o /dev/null -w "%{http_code}\\n" https://$SA.blob.core.windows.net/product-images/mug.svg''')}
<p><code>409</code> (<em>PublicAccessNotPermitted</em>; a browser or newer client may show <code>401</code> or <code>403</code> instead): nobody reaches the pictures directly; only the app's identity can read them. In production you would also add a private endpoint and close the account's public network path.</p>
<h2>8. Check your work</h2>
{code('''curl -s $URL/healthz | grep -q '"status":"ok"' && echo "ShopKart is up at $URL"''')}
<p><strong>What you should see:</strong> <em>ShopKart is up at https://app-shopkart-...azurewebsites.net</em>; the page works in your browser; at least three blobs in <code>orders</code>; and <code>receipt_valid: true</code> for your order.</p>
<h2>9. Clean up</h2>
<p>Keep everything for part 3. The B1 plan bills about ₹1.7 an hour while it exists, even with no visitors, so do part 3 today. If you have to stop for longer, delete only the app and its plan (part 1's resources stay and cost paise), and when you are back run this lab again from step 2, or from step 1 if <code>ls ~/shopkart.zip</code> finds nothing (Cloud Shell without storage forgets your files):</p>
{code('''SA=shopkartimg$TAG; KV=kv-shopkart-$TAG; APP=$(az webapp list -g rg-azlab-capstone --query "[0].name" -o tsv)
az webapp delete -g rg-azlab-capstone -n $APP
az appservice plan list -g rg-azlab-capstone --query "[].name" -o tsv''')}
<p><strong>What you should see:</strong> nothing listed: deleting the last app in a plan deletes the plan too. If <code>plan-shopkart</code> is still listed, run <code>az appservice plan delete -g rg-azlab-capstone -n plan-shopkart --yes</code>.</p>
"""

P3 = f"""<p><strong>Where / cost:</strong> the Azure portal and Cloud Shell (Bash). About 20 minutes, most of it the design review. A second B1 instance for a few minutes costs well under a rupee, and at the end everything is deleted.</p>
<p><strong>Continue from</strong> Capstone lab, part 2: you need <code>rg-azlab-capstone</code> with the running web app <code>app-shopkart-&lt;tag&gt;</code>.</p>
<p><strong>Goal:</strong> prove what you built with a fleet query and a live check on two instances, review the design against the five pillars, then delete everything and show that nothing is left.</p>
<h2>1. Inspect the fleet</h2>
<p>In the portal search bar, type <strong>Resource Graph Explorer</strong> and open it. Run:</p>
{code('''resources
| where tags.app == 'shopkart'
| project name, type, location, env = tostring(tags.env)''', "kusto")}
{code('''PID=$(az identity show -g rg-azlab-capstone -n id-shopkart-web --query principalId -o tsv)
az role assignment list --assignee $PID --all --query "[].[roleDefinitionName, scope]" -o tsv | awk -F'\\t' '{n=split($2,s,"/"); print $1"  ->  "s[n-1]"/"s[n]}\'''')}
<p><strong>What you should see:</strong> every ShopKart resource (the storage account, the key vault, the identity, the App Service plan and the web app), all in Central India (the plan and the app in South India if you used that fallback) with env dev; then exactly three roles for the identity: reader on <code>product-images</code>, contributor on <code>orders</code> and secrets user on <code>order-signing-key</code>.</p>
<h2>2. A live check on two instances</h2>
<p>First save the app's address, so the clean-up proof can use it even if Cloud Shell restarts:</p>
{code('''APP=$(az webapp list -g rg-azlab-capstone --query "[0].name" -o tsv)
URL=https://$(az webapp show -g rg-azlab-capstone -n $APP --query defaultHostName -o tsv)
echo "export URL=$URL" >> ~/.bashrc; echo $URL''')}
<p>On the free F1 plan, stop here and go to step 3: it has one instance only. On B1, add a second instance:</p>
{code('''az appservice plan update -g rg-azlab-capstone -n plan-shopkart --number-of-workers 2 --query sku.capacity
sleep 60
for i in 1 2 3 4 5 6 7 8; do curl -s -m 30 $URL/healthz | python3 -c "import json,sys; print(json.load(sys.stdin).get('instance','?'))" 2>/dev/null || echo starting; done''')}
<p><strong>What you should see:</strong> <code>2</code>, then two different instance ids among the eight answers (if you see only one, or <code>starting</code>, the new instance is still starting, which can take a few minutes: run the loop again; adding <code>| sort | uniq -c</code> after <code>done</code> counts the answers per instance). Now open the address in your browser and place one order. Either instance can answer, and both read the catalogue and write orders in the same Blob containers: that is why ShopKart keeps nothing on its own machine, and why it can scale out at all. Then go back to one instance:</p>
{code('''az appservice plan update -g rg-azlab-capstone -n plan-shopkart --number-of-workers 1 --query sku.capacity''')}
<h2>3. Design review: three ways and five pillars</h2>
<p>Open an editor with <code>code review.md</code> and write short answers. This is the part an architect is paid for.</p>
<ul><li><strong>Way one, VMs:</strong> using the Compute and Networking labs, how would you build ShopKart on a zone-spread scale set behind a Standard load balancer, with NAT Gateway and no public IPs on the VMs? What would you now patch yourself?</li><li><strong>Way two, Container Apps:</strong> what would change if ShopKart ran as a container (an image, a registry, revisions, scale to zero)? When is that worth it over App Service?</li><li><strong>Way three, Functions:</strong> which parts of ShopKart (picture thumbnails, order processing, a nightly sales summary) move to Functions with Event Grid and Service Bus, and which stay on App Service? Why?</li><li><strong>Reliability:</strong> what happens if a zone fails? What are your RPO and RTO for orders, and which setting of the storage account delivers them?</li><li><strong>Security:</strong> who can read <code>orders</code>, and how? Anyone can place an order without signing in, as often as they like: what would stop someone filling <code>orders</code> (sign-in, rate limits, a WAF)? What would you change before real customers' details went into an order?</li><li><strong>Cost:</strong> what does this cost per month at low traffic? Nothing here idles to zero: what would?</li><li><strong>Operational excellence:</strong> how do you roll back a bad release (a deployment slot swap, or the previous zip), and which alert wakes the on-call engineer (hint: <code>/healthz</code>)?</li><li><strong>Performance efficiency:</strong> where would a cache or Front Door help most?</li></ul>
<h2>4. Check your work</h2>
<p>The fleet query lists every ShopKart resource, the identity has exactly three roles, two instances answered, and <code>review.md</code> has an answer under each of the eight points. Copy it somewhere outside Cloud Shell if you want to keep it.</p>
<h2>5. Clean up, and show that nothing is left</h2>
<p>Two steps, both required: delete the group, then purge the vault (soft delete keeps it, and its name, for 7 days otherwise).</p>
<p><strong>Delete the group</strong> in the portal:</p>
<ol><li>In the portal search bar, type <strong>Resource groups</strong> and open it. Select <code>rg-azlab-capstone</code>.</li><li>Select <strong>Delete resource group</strong> in the top bar.</li><li>Type <code>rg-azlab-capstone</code> in the confirmation box, then select <strong>Delete</strong> (and <strong>Delete</strong> again if a second confirmation appears).</li></ol>
<p>Or in Cloud Shell: <code>az group delete --name rg-azlab-capstone --yes --no-wait</code>.</p>
<p><strong>Then purge the vault</strong> in Cloud Shell, whichever way you deleted the group. The first line waits until the group is gone:</p>
{code('''az group wait --name rg-azlab-capstone --deleted
for v in $(az keyvault list-deleted --query "[?starts_with(name,'kv-shopkart-')].name" -o tsv); do az keyvault purge -n $v; done''')}
<p>Now prove it. <code>echo $URL</code> must print the app's address (step 2 saved it; without Cloud Shell storage it falls back to <code>app-shopkart-$TAG</code>, so set <code>TAG</code> first if it is empty, and use your own name if you changed it in part 2), or the first check proves nothing:</p>
{code('''source ~/.bashrc; [ -n "$URL" ] || URL=https://app-shopkart-$TAG.azurewebsites.net; echo $URL
curl -s -m 10 -o /dev/null -w "%{http_code}\\n" $URL/healthz
az group list --query "[?starts_with(name, 'rg-azlab')].name" -o tsv
az keyvault list-deleted --query "[?starts_with(name,'kv-shopkart-')].name" -o tsv
sed -i '/^export URL=https:..app-shopkart/d' ~/.bashrc; rm -rf ~/shopkart-seed ~/shopkart ~/shopkart.zip''')}
<p><strong>What you should see:</strong> the app's address, then <code>404</code> or <code>000</code> (the app no longer answers), and the two lists print nothing. If a group is listed, delete it too. What is left by design: the Cloud Shell storage resource group if you chose storage (a few rupees a month), NetworkWatcherRG (free, created automatically with your first network), and the azlab-monthly budget. You can delete them once the course is done.</p>
"""

for n, body in ((1, P1), (2, P2), (3, P3)):
    (ROOT / f"labs/azure-foundation.capstone-shopkart-{n}/guide.html").write_text(body)
print("written")
