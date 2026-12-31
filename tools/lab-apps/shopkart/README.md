# ShopKart (Azure Foundation capstone app, wm-lms LV-11)

The small shop the capstone labs `azure-foundation.capstone-shopkart-1/2/3` deploy. Products and pictures come from
the private `product-images` container, orders go to `orders`, both through the managed identity; each order receipt
is an HMAC signed with `ORDER_SIGNING_KEY`, which App Service fills from Key Vault (a Key Vault reference read as the identity).

- `app.py`, `requirements.txt`: part 2 has the learner write exactly these in Cloud Shell, zip them and deploy the
  zip to App Service (`az webapp deploy`, Oryx installs the packages). No registry or image: Azure pauses registry
  builds on free-credit subscriptions. `tools/tests/test_lab_apps.py` fails if the guide and these files differ.
- `Dockerfile`: only for running the app locally in a container; the labs don't use it.
- `seed/`: the catalogue part 1 makes in Cloud Shell (same check).
- `mk_guides.py` writes the three guides from these files (`python3 tools/lab-apps/shopkart/mk_guides.py .`): change the guide text there, not in the HTML.

Run it locally against Azurite (no Azure):

```bash
npx azurite-blob --location /tmp/az --skipApiVersionCheck --loose &
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
# create containers product-images and orders, upload seed/ to product-images, then:
LOCAL_STORAGE_CONNECTION=UseDevelopmentStorage=true STORAGE_URL=x ORDER_SIGNING_KEY=dev \
  .venv/bin/gunicorn -b 127.0.0.1:8000 app:app
```
