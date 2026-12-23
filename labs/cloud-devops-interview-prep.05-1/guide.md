# Lab: Containerise a small web app in Codespaces

**Goal:** Add a small Flask app with a health endpoint and tests to your `devops-portfolio-app` repository, package it with a Dockerfile, run the container in a GitHub Codespace and push everything to `main`.

**Where and cost:** A GitHub Codespace on your public `devops-portfolio-app` repository. Allow about 15 minutes. Codespaces use your free monthly allowance for personal accounts; check your usage under **Settings > Billing and licensing** and stop the codespace when you finish.

## Before you start

- You need the `devops-portfolio-app` repository with its README and Mermaid diagram.
- The default Codespaces image already includes Python and Docker, so there is nothing to install on your computer.

## Step 1: Open a Codespace

1. On github.com, open your `devops-portfolio-app` repository.
2. Click **Code**, open the **Codespaces** tab and click **Create codespace on main**.
3. Wait for VS Code to open in the browser with a terminal at the bottom. If you don't see a terminal, choose **Terminal > New Terminal** from the menu (the icon with three lines at the top left).

## Step 2: Add the app, requirements and tests

1. Create `app.py`:

   ```bash
   cat > app.py <<'PY'
   from flask import Flask, jsonify

   app = Flask(__name__)


   @app.get("/")
   def home():
       return jsonify(message="Hello from devops-portfolio-app")


   @app.get("/healthz")
   def healthz():
       return jsonify(status="ok")
   PY
   ```

2. Create `requirements.txt` with pinned versions:

   ```bash
   cat > requirements.txt <<'TXT'
   flask==3.1.3
   gunicorn==27.0.1
   TXT
   ```

3. Create `test_app.py`:

   ```bash
   cat > test_app.py <<'PY'
   from app import app


   def test_home():
       client = app.test_client()
       response = client.get("/")
       assert response.status_code == 200


   def test_healthz():
       client = app.test_client()
       response = client.get("/healthz")
       assert response.status_code == 200
       assert response.get_json() == {"status": "ok"}
   PY
   ```

4. Add a `.gitignore` so local files never reach the repository:

   ```bash
   printf '__pycache__/\n*.pyc\n.venv/\n.pytest_cache/\n.env\n' > .gitignore
   ```

## Step 3: Run the tests

1. Install the dependencies and pytest. pytest is only needed for testing, so it is not in `requirements.txt`:

   ```bash
   pip install -r requirements.txt pytest==9.2.0
   ```

2. Run the tests:

   ```bash
   pytest -q
   ```

   You should see `2 passed`. If a test fails, compare your files with the ones above.

## Step 4: Write the Dockerfile and `.dockerignore`

1. Create `Dockerfile`, as explained in the Dockerfile lesson:

   ```bash
   cat > Dockerfile <<'DOCKER'
   FROM python:3.12-slim

   ENV PYTHONDONTWRITEBYTECODE=1 \
       PYTHONUNBUFFERED=1

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY app.py .

   RUN useradd --create-home --uid 10001 appuser
   USER appuser

   EXPOSE 8000

   HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
     CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"

   CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "app:app"]
   DOCKER
   ```

2. Create `.dockerignore`:

   ```bash
   printf '.git\n.github\n.venv\n__pycache__\n*.pyc\n.pytest_cache\n.env\ndocs\n' > .dockerignore
   ```

## Step 5: Build and run the container

1. Build the image:

   ```bash
   docker build -t devops-portfolio-app .
   ```

   The build ends with a line naming the image `devops-portfolio-app:latest`. This local tag is fine; the pipeline uses pinned tags later.

2. Run it:

   ```bash
   docker run --rm -p 8000:8000 devops-portfolio-app
   ```

   Gunicorn logs a line saying it is listening at `http://0.0.0.0:8000`. Leave it running.

3. Codespaces shows a notification that an application is running on port 8000. Click **Open in Browser**. If you miss it, open the **Ports** tab next to **Terminal**, find port `8000` and click the globe icon in the **Forwarded Address** column. The page shows `{"message":"Hello from devops-portfolio-app"}`.

4. Add `/healthz` to the end of the address in the browser. You should see `{"status":"ok"}`.

5. Optional: open a second terminal (the **+** icon in the terminal panel) and check from the command line:

   ```bash
   curl http://localhost:8000/healthz
   docker ps
   ```

   After about 10 seconds, `docker ps` shows the container's status as `(healthy)`.

## Step 6: Commit and push

1. Stop the container: click the first terminal and press Ctrl+C.
2. In the **Source Control** view (the branch icon in the left bar), type the message `Add Flask app, tests and Dockerfile` and click **Commit**, then **Sync Changes**. If VS Code asks whether to stage all changes, choose **Yes**.

Command-line fallback:

```bash
git add app.py requirements.txt test_app.py Dockerfile .dockerignore .gitignore
git commit -m "Add Flask app, tests and Dockerfile"
git push
```

## Check your work

- `docker run` served the app in the Codespace and `/healthz` returned `{"status":"ok"}`.
- On github.com, the `main` branch of `devops-portfolio-app` shows `app.py`, `requirements.txt`, `test_app.py`, `Dockerfile`, `.dockerignore` and `.gitignore`.

## Clean up

- Stop the container with Ctrl+C if it is still running. The `--rm` flag removes it automatically.
- Stop the codespace: on github.com go to **Code > Codespaces**, open the **...** menu next to your codespace and choose **Stop codespace**.
- Keep the repository and the codespace. The next lab adds a pipeline to this same repository.
