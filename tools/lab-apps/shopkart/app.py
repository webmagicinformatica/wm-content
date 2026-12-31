"""ShopKart: a small shop for the Azure capstone. Products and images come from private Blob storage, orders are
written to Blob, and each order receipt is signed with a secret from Key Vault. No password or key is in the code:
the app signs in to Storage as the managed identity, and App Service puts the Key Vault secret in an app setting."""
import hashlib, hmac, json, logging, os, uuid
from datetime import datetime, timezone

from azure.core.exceptions import ResourceNotFoundError
from azure.identity import ManagedIdentityCredential
from azure.storage.blob import BlobServiceClient
from flask import Flask, Response, abort, jsonify, request

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("shopkart")
logging.getLogger("azure").setLevel(logging.WARNING)  # no HTTP header dumps in the log stream
app = Flask(__name__)

STORAGE_URL = os.environ["STORAGE_URL"]                # https://<account>.blob.core.windows.net
SIGNING_KEY = os.environ.get("ORDER_SIGNING_KEY", "")  # from Key Vault, through the identity
INSTANCE = (os.environ.get("WEBSITE_INSTANCE_ID") or os.environ.get("HOSTNAME") or "local")[:12]  # which instance answered
CLIENT_ID = os.environ.get("AZURE_CLIENT_ID")          # which managed identity to use
if os.environ.get("LOCAL_STORAGE_CONNECTION"):         # local testing only (Azurite)
    blobs = BlobServiceClient.from_connection_string(os.environ["LOCAL_STORAGE_CONNECTION"])
else:
    blobs = BlobServiceClient(STORAGE_URL, credential=ManagedIdentityCredential(client_id=CLIENT_ID))
images, orders = blobs.get_container_client("product-images"), blobs.get_container_client("orders")


def products():
    return json.loads(images.download_blob("products.json").readall())


def sign(order):
    body = json.dumps(order, sort_keys=True).encode()
    return hmac.new(SIGNING_KEY.encode(), body, hashlib.sha256).hexdigest()[:16]


@app.get("/healthz")
def healthz():
    try:
        count = len(products())
        storage = f"ok: {count} products read as identity {CLIENT_ID or 'local'}"
    except Exception as e:  # shown so a missing role is easy to spot
        storage = f"error: {type(e).__name__}"
    if SIGNING_KEY.startswith("@Microsoft.KeyVault("):  # App Service could not resolve the reference
        secret = "Key Vault reference not resolved (check the identity's role and keyVaultReferenceIdentity)"
    else:
        secret = "loaded from Key Vault (value not shown)" if SIGNING_KEY else "missing"
    ok = storage.startswith("ok") and secret.startswith("loaded")
    return jsonify(status="ok" if ok else "error", storage=storage, signing_key=secret, instance=INSTANCE), 200 if ok else 500


@app.get("/api/products")
def api_products():
    return jsonify(products())


@app.get("/img/<name>")
def image(name):
    if name not in {p["image"] for p in products()}:
        abort(404)
    try:
        blob = images.download_blob(name)
    except ResourceNotFoundError:
        abort(404)
    return Response(blob.readall(), mimetype=blob.properties.content_settings.content_type or "image/svg+xml")


@app.post("/api/orders")
def place_order():
    catalog = {p["id"]: p for p in products()}
    body = request.get_json(silent=True)
    raw = body.get("items") if isinstance(body, dict) else None
    lines = []
    for i in raw if isinstance(raw, list) else []:
        qty = i.get("qty", 1) if isinstance(i, dict) else None
        if not isinstance(i, dict) or not isinstance(i.get("id"), str) or i["id"] not in catalog \
                or not isinstance(qty, int) or isinstance(qty, bool):
            return jsonify(error="each item needs a product id and a whole-number qty"), 400
        p = catalog[i["id"]]
        lines.append({"id": p["id"], "name": p["name"], "qty": min(20, max(1, qty)), "price": p["price"]})
    if not lines:
        return jsonify(error="no items"), 400
    order = {"id": uuid.uuid4().hex[:8], "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "lines": lines, "total": sum(l["qty"] * l["price"] for l in lines)}
    order["receipt"] = sign(order)
    orders.upload_blob(f"{order['id']}.json", json.dumps(order, indent=2), overwrite=False)
    log.info("order %s saved to orders/%s.json, total %s", order["id"], order["id"], order["total"])
    return jsonify(order), 201


@app.get("/api/orders/<oid>")
def check_order(oid):
    if not oid.isalnum():
        abort(404)
    try:
        raw = orders.download_blob(f"{oid}.json").readall()
    except ResourceNotFoundError:
        abort(404)
    try:
        order = json.loads(raw)
        receipt = str(order.pop("receipt"))
        valid = hmac.compare_digest(receipt, sign(order))
    except (ValueError, KeyError, AttributeError, TypeError):
        return jsonify(error="not a ShopKart order"), 400
    return jsonify(order=oid, receipt=receipt, receipt_valid=valid)


@app.get("/")
def home():
    return PAGE


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>ShopKart</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
body{font-family:system-ui,sans-serif;margin:0;background:#f6f7fb;color:#1d2433}
header{background:#1f3b73;color:#fff;padding:14px 24px;display:flex;justify-content:space-between;align-items:center}
h1{margin:0;font-size:22px}main{max-width:960px;margin:24px auto;padding:0 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px}
.card,.panel{background:#fff;border-radius:10px;box-shadow:0 1px 4px #0002;padding:14px}
.card img{width:100%;height:140px;object-fit:contain;background:#eef1f8;border-radius:8px}
button{background:#1f3b73;color:#fff;border:0;border-radius:6px;padding:8px 14px;cursor:pointer;font-size:15px}button:disabled{opacity:.45;cursor:default}
.panel{margin-top:20px}.muted{color:#5b6478}.ok{color:#137333;font-weight:600}
</style></head><body><header><h1>ShopKart</h1><span id="count">Cart: 0</span></header><main>
<div class="grid" id="products"></div>
<div class="panel"><h2>Your cart</h2><div id="cart" class="muted">Empty</div>
<p><button id="checkout" disabled>Place order</button></p><div id="receipt"></div></div></main>
<script>
let cart={},items=[];const rupees=n=>"\\u20b9"+n.toLocaleString("en-IN");
function draw(){const rows=Object.entries(cart);document.getElementById("count").textContent="Cart: "+rows.reduce((a,[,q])=>a+q,0);
document.getElementById("cart").innerHTML=rows.length?rows.map(([id,q])=>{const p=items.find(x=>x.id==id);return q+" \\u00d7 "+p.name+" "+rupees(q*p.price)}).join("<br>"):"Empty";
document.getElementById("checkout").disabled=!rows.length}
fetch("/api/products").then(r=>r.json()).then(ps=>{items=ps;document.getElementById("products").innerHTML=ps.map(p=>
'<div class="card"><img src="/img/'+p.image+'" alt=""><h3>'+p.name+'</h3><p class="muted">'+rupees(p.price)+'</p><button data-id="'+p.id+'">Add to cart</button></div>').join("");
document.querySelectorAll("[data-id]").forEach(b=>b.onclick=()=>{cart[b.dataset.id]=(cart[b.dataset.id]||0)+1;draw()})});
document.getElementById("checkout").onclick=async()=>{const r=await fetch("/api/orders",{method:"POST",headers:{"Content-Type":"application/json"},
body:JSON.stringify({items:Object.entries(cart).map(([id,qty])=>({id,qty}))})});const o=await r.json().catch(()=>({}));
if(!r.ok){document.getElementById("receipt").textContent=o.error||("Order failed: HTTP "+r.status);return}cart={};draw();
document.getElementById("receipt").innerHTML='<p class="ok">Order '+o.id+' placed: '+rupees(o.total)+'</p><p class="muted">Receipt '+o.receipt+', saved as orders/'+o.id+'.json</p>'};
</script></body></html>"""
