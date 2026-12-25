# Lab: Scan an image, fix it in two lines, and gate it

**Goal:** scan a Python API image built on an old base with Trivy, cut the findings by changing two lines of its Dockerfile, turn the scan into a gate that fails on HIGH and CRITICAL findings, and produce an SBOM.

**Where and cost:** your `docker-lab` Codespace (Docker Engine 29 through Docker-in-Docker). About 35 minutes. Trivy runs as a container, so there is nothing to install. Nothing here costs money within the free monthly Codespaces allowance.

## Before you start

- Start your `docker-lab` Codespace (**Code > Codespaces** on the repository page) and open a terminal.
- `docker version` shows a Server section with Engine 29.x.
- The numbers you see in this lab depend on the day: new vulnerabilities are published daily. Compare your own before and after numbers rather than expecting exact values.

## 1. Build the API on an old base image

1. Create the lab folder and the app:

   ```bash
   mkdir -p /workspaces/docker-lab/10-scan/app && cd /workspaces/docker-lab/10-scan
   cat > app/main.py <<'EOF'
   import os

   from fastapi import FastAPI

   app = FastAPI(title="Product API")

   PRODUCTS = [
       {"id": 1, "name": "Coffee mug", "price": 249},
       {"id": 2, "name": "Notebook", "price": 99},
       {"id": 3, "name": "Desk lamp", "price": 1299},
   ]


   @app.get("/health")
   def health():
       return {"status": "ok"}


   @app.get("/products")
   def products():
       return PRODUCTS


   @app.get("/version")
   def version():
       return {"version": os.getenv("APP_VERSION", "dev")}
   EOF
   printf 'fastapi==0.168.4\nuvicorn==0.58.0\n' > requirements.txt
   ```

2. Create a `Dockerfile` pinned to an old patch release of Python, built on Debian 12:

   ```bash
   cat > Dockerfile <<'EOF'
   FROM python:3.13.0-slim-bookworm
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY app ./app
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   EOF
   ```

3. Build it and check that it works:

   ```bash
   docker build -t shop-api:old .
   docker run -d --name api-old -p 8000:8000 shop-api:old
   sleep 2 && curl -s localhost:8000/products
   docker rm -f api-old
   ```

   curl prints the three products as JSON.

## 2. Scan it with Trivy

4. Create a cache volume so Trivy downloads its vulnerability database only once, then scan:

   ```bash
   docker volume create trivy-cache
   docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache \
     ghcr.io/aquasecurity/trivy:0.77.0 image --scanners vuln shop-api:old
   ```

   The first run downloads the database (a minute or so). The Docker socket mount lets Trivy read your local image. Scroll to the summary at the top of the report: a row for the operating system (`shop-api:old (debian 12.8)`), then one row for each Python package. Under each table, a `Total:` line counts findings by severity, for example `Total: 492 (UNKNOWN: 26, LOW: 162, MEDIUM: 221, HIGH: 74, CRITICAL: 9)`. Almost all of them are in Debian packages: the base image, not your code.

5. Show only what matters for a decision, the serious findings that already have a fix:

   ```bash
   docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache \
     ghcr.io/aquasecurity/trivy:0.77.0 image -q --scanners vuln \
     --severity HIGH,CRITICAL --ignore-unfixed shop-api:old
   ```

   Write down the `Total:` number. The `Fixed Version` column shows that each finding has a newer package available.

## 3. Fix it in two lines

6. Change the base to the current `python:3.13-slim` (Debian 13), and remove `pip` from the final image, because the app does not need it at runtime:

   ```bash
   sed -i 's/^FROM python:3.13.0-slim-bookworm/FROM python:3.13-slim/' Dockerfile
   sed -i 's/^RUN pip install --no-cache-dir -r requirements.txt$/RUN pip install --no-cache-dir -r requirements.txt \&\& pip uninstall -y pip/' Dockerfile
   head -4 Dockerfile
   ```

   The first lines now read `FROM python:3.13-slim` and `RUN pip install --no-cache-dir -r requirements.txt && pip uninstall -y pip`.

7. Rebuild under a new tag and scan both images the same way:

   ```bash
   docker build -t shop-api:fixed .
   for tag in old fixed; do
     docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache \
       ghcr.io/aquasecurity/trivy:0.77.0 image -q --scanners vuln shop-api:$tag | grep -E '^(shop-api|Python)|^Total'
   done
   ```

   The fixed image has far fewer findings in total, often less than half. The remaining ones are mostly LOW and MEDIUM, or have no fix yet.

   Why remove pip? Pip bundles its own copies of several libraries (such as `urllib3`), and a scanner reports them like any other package. Without pip in the runtime image, those findings disappear too.

## 4. Make the scan a gate

8. Run the gate against both images and print each exit code:

   ```bash
   for tag in old fixed; do
     docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache \
       ghcr.io/aquasecurity/trivy:0.77.0 image -q --scanners vuln \
       --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 shop-api:$tag > /dev/null
     echo "shop-api:$tag exit code: $?"
   done
   ```

   You see `shop-api:old exit code: 1` and `shop-api:fixed exit code: 0`. A CI job that runs this command stops on the old image and passes the fixed one. If the fixed image also returns `1` on the day you run this, a fix was released very recently: rebuild with `docker build --pull -t shop-api:fixed .` and run the gate again.

## 5. Generate an SBOM

9. Write a CycloneDX SBOM of the fixed image into the lab folder:

   ```bash
   docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache \
     -v "$PWD":/out ghcr.io/aquasecurity/trivy:0.77.0 image -q \
     --format cyclonedx --output /out/sbom.cdx.json shop-api:fixed
   ```

10. Read a few entries with `jq` (if the Codespace says `jq: command not found`, run `sudo apt-get update && sudo apt-get install -y jq` first):

    ```bash
    jq '.components | length' sbom.cdx.json
    jq -r '.components[] | select(.name=="fastapi" or .name=="uvicorn" or .name=="openssl") | "\(.name) \(.version)"' sbom.cdx.json
    ```

    The first prints the number of components (around a hundred). The second prints `fastapi 0.168.4`, `uvicorn 0.58.0` and the OpenSSL version from Debian. This is the list you would search when the next advisory appears.

## 6. Record what remains

11. List the HIGH findings that have no fix yet, and write a short note:

    ```bash
    docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v trivy-cache:/root/.cache \
      ghcr.io/aquasecurity/trivy:0.77.0 image -q --scanners vuln --severity HIGH --format json shop-api:fixed \
      | jq '[.Results[].Vulnerabilities[]? | select(.Status=="affected")] | length'
    cat > findings.md <<'EOF'
    # Scan notes: shop-api

    - Old base (python:3.13.0-slim-bookworm): many HIGH and CRITICAL findings with fixes available; the gate fails.
    - Fixed base (python:3.13-slim) and pip removed: no HIGH or CRITICAL findings with a fix; the gate passes.
    - Remaining: HIGH findings with status "affected" (no fixed version yet) in Debian packages, plus LOW and MEDIUM ones.
      Plan: rebuild weekly with --pull, and review these when fixes appear.
    EOF
    git add . && git commit -m "Lab 10: scan, fix and gate the API image" && git push
    ```

    The number is how many HIGH findings are still marked `affected`, meaning Debian has not released a fix. That is why the gate uses `--ignore-unfixed`: you cannot act on them today, but you note them and rebuild regularly.

## Check your work

- The total number of findings for `shop-api:fixed` is much lower than for `shop-api:old`.
- The gated scan returns exit code `1` on `shop-api:old` and `0` on `shop-api:fixed`.
- `sbom.cdx.json` exists and `jq` finds `fastapi` and `uvicorn` in it.

## Clean up

```bash
docker image rm shop-api:old shop-api:fixed
docker volume rm trivy-cache
```

Keep the Trivy image (`ghcr.io/aquasecurity/trivy:0.77.0`) if you go on to the hardening lab or the CI lab; otherwise remove it with `docker image rm ghcr.io/aquasecurity/trivy:0.77.0`. Stop the Codespace when you take a break; it keeps your files. Delete it only after the last lab. Nothing here costs money within the free monthly Codespaces allowance.
