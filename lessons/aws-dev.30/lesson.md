# Packaging Lambda functions: .zip archives, container images, layers and dependencies

A function works on your laptop, but in AWS Lambda it fails with `No module named 'requests'`. The code was uploaded; its dependencies weren't. Packaging decides what Lambda actually runs, how fast it starts, and how easily several functions share code.

## Three ways to package

| Method | Limit | Good for |
|---|---|---|
| **.zip archive** (direct upload) | 50 MB zipped | Most functions |
| **.zip archive via Amazon S3** | 250 MB unzipped, including all layers | Bigger .zip packages |
| **Container image** from Amazon ECR | 10 GB | Large dependencies, existing container tooling |

The 250 MB unzipped limit counts the function code **and every layer** together. If you hit it, move to a container image.

## Building a .zip with dependencies

Install dependencies **into the package folder**, then zip the folder:

```bash
pip install -r requirements.txt -t package/
cp app.py package/
cd package && zip -r ../function.zip .
aws lambda update-function-code --function-name orders --zip-file fileb://../function.zip
```

For Node.js, `npm ci --omit=dev` keeps development tools out. Build for the function's **architecture**: a library with compiled parts built for x86_64 won't load on an arm64 function. Building inside a matching container (`sam build --use-container`) avoids that.

## Layers

A **layer** is a .zip archive that Lambda extracts into `/opt` in the execution environment. Use layers to share a library or a custom runtime across many functions, or to keep a big dependency out of each function's package.

- A function can use up to **five layers**.
- Layers are **versioned** and immutable. Publishing a new layer version doesn't change functions: each function names a specific layer version, so you update the function configuration (and publish a new function version) to pick it up.
- Layers count towards the 250 MB unzipped limit.
- Container image functions don't use layers; you add the files to the image instead.

## Container images

A container image function is built from an **AWS base image** for your runtime, or from any image that includes the **runtime interface client**. Push it to **Amazon ECR** in the same account and Region, then point the function at it.

```dockerfile
FROM public.ecr.aws/lambda/python:3.13
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app.py .
CMD ["app.handler"]
```

To test locally, the AWS base images include the **runtime interface emulator**: run the container and send an event to it over HTTP. A function is either .zip or image: you can't switch an existing function's package type.

## Smaller is faster

Package size affects cold start time. Keep packages lean:

- remove tests, docs and unused libraries;
- bundle and tree-shake JavaScript with esbuild;
- don't ship the AWS SDK if the runtime already includes a suitable version (but pin your own if you need a specific one).

## Keep configuration out of the package

Build one package and deploy it everywhere. Put settings in environment variables, Parameter Store or AWS AppConfig, not in the code. Then dev, test and prod run the same artifact.

**Code signing** with AWS Signer lets you require that only signed, unchanged packages are deployed to a function.

## Worked example

An image-processing function needs a 180 MB library. As a .zip it hits the limit with the other dependencies. Two options:

1. Move the library into a layer shared by three functions: still limited to 250 MB in total per function.
2. Build a container image from the AWS Python base image: up to 10 GB, built and scanned in the existing container pipeline.

The team picks the container image, because the library will grow.

## Try it

1. In AWS CloudShell, create `app.py` that imports `requests`, install it with `pip install requests -t package/`, zip and create a Python function.
2. Invoke it, then move `requests` into a layer, attach the layer, and redeploy the function without it.
3. Clean up: delete the function and the layer versions.

## Exam tips

- "Unable to import module" usually means dependencies weren't packaged, or the handler name is wrong.
- Over 250 MB unzipped, or need for container tooling: **container image** (up to 10 GB, stored in ECR).
- Shared code across functions: **layers** (up to five, extracted to `/opt`).
- Built on a Mac or x86 but deployed to arm64? Rebuild for the right architecture.

## Key terms

- **Deployment package**: the .zip archive or container image a function runs.
- **Layer**: a versioned .zip of shared files mounted at `/opt`.
- **Runtime interface client / emulator**: the pieces that let any image run on Lambda, and be tested locally.
