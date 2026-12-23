# A lightweight vision app: image input and image output in Python

You've described a photo in the playground and generated a picture in the images playground. Now you want both in one small program: give it a photo, get back a description and a list of what's in it, then create a new image from a prompt. With the Foundry SDK and the OpenAI client, `vision.py` is about forty lines of **Python**.

## What you need

- A **Microsoft Foundry** project with two deployments: a **vision-capable chat model** (for example gpt-5.4-mini, or a newer model in the catalog) and an **image generation model** (for example a gpt-image model). Image models need their own deployment, have their own quota and aren't available in every region, so check the model card before you deploy.
- Python 3.10 or later, in a virtual environment, with the packages:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install "azure-ai-projects>=2.3.0" azure-identity openai
export PROJECT_ENDPOINT="https://<resource>.services.ai.azure.com/api/projects/<project>"
export OPENAI_ENDPOINT="https://<resource>.openai.azure.com/openai/v1/"
export MODEL_DEPLOYMENT="gpt-5.4-mini"
export IMAGE_DEPLOYMENT="<your-image-deployment>"
```

Use your own deployment names. The project endpoint accepts Microsoft Entra ID only, so sign in with `az login` (Azure Cloud Shell is already signed in).

## Two clients, one sign-in

`AIProjectClient` connects to the project, and `get_openai_client()` returns an OpenAI client for your chat deployment. For image generation, Microsoft's image samples call the resource's **OpenAI v1 endpoint** (`https://<resource>.openai.azure.com/openai/v1/`, shown on the project's **Home** page) rather than the project endpoint, so the app makes a second OpenAI client for it. Both sign in with Microsoft Entra ID, so no key is stored:

```python
import base64, json, os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import BadRequestError, OpenAI

credential = DefaultAzureCredential()
project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=credential)
client = project.get_openai_client()

token_provider = get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")
image_client = OpenAI(base_url=os.environ["OPENAI_ENDPOINT"], api_key=token_provider)
```

The playground's code view shows the same calls with the OpenAI SDK and an API key on the v1 endpoint.

## Image in: describe a photo

Read the local file, encode it as **base64** and wrap it in a **data URL**. Then send it as an `input_image` part next to an `input_text` part:

```python
with open("desk.jpg", "rb") as f:
    data_url = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode("utf-8")

response = client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    instructions="You describe photos accurately and briefly.",
    input=[{"role": "user", "content": [
        {"type": "input_text", "text": "Describe this photo in one sentence. Then list the objects "
                                       "as JSON in the form {\"objects\": [\"...\"]}."},
        {"type": "input_image", "image_url": data_url},
    ]}],
)
print(response.output_text)
```

### Asking for structured output

A free-text description is fine for people. If your program needs to use the answer, ask for **JSON** and parse it. For example, ask only for `{"objects": [...]}` in a second request and read it with `json.loads(response.output_text)`. Wrap the parse in `try`/`except json.JSONDecodeError`, because a generative model can still return something slightly different. For strict guarantees, check the current documentation for structured outputs with a JSON schema.

## Image out: generate and save

Call `images.generate` on the **image deployment**, through `image_client`. The result holds base64 image data that you decode and write to a file:

```python
try:
    img = image_client.images.generate(model=os.environ["IMAGE_DEPLOYMENT"],
                                       prompt="A tidy wooden desk with a laptop and a plant, soft morning light",
                                       size="1024x1024")
    with open("output.png", "wb") as f:
        f.write(base64.b64decode(img.data[0].b64_json))
    print("Saved output.png")
except BadRequestError as err:
    print("The request was refused:", err.message)
```

## Handling errors

| Error | Usual cause | Fix |
|---|---|---|
| **400** (`BadRequestError`) about content | the prompt or image was **blocked by guardrails** (the content filter) | tell the user, and rephrase the prompt; don't retry the same request in a loop |
| **401 or 403** | your identity lacks access | assign the **Foundry User** role on the Foundry resource |
| **404** | wrong deployment name, or the image model isn't deployed | check `MODEL_DEPLOYMENT` and `IMAGE_DEPLOYMENT` |
| **429** | quota or rate limit reached | wait and retry; image models often have small quotas |

Catching `BadRequestError` lets the app explain a blocked request instead of crashing.

## A worked example

You run `python3 vision.py` in Azure Cloud Shell with a photo of a desk. The app prints "A wooden desk with a laptop, a mug and a small plant by a window", then `{"objects": ["desk", "laptop", "mug", "plant", "window"]}`, which your code parses into a Python list. Next it generates a new image from the prompt and prints "Saved output.png". You download `output.png` from Cloud Shell (**Manage files** > **Download**) and open it. When you change the prompt to something violent, the app prints "The request was refused" with the guardrail's message instead of a stack trace.

## Try it

1. In Azure Cloud Shell, create the virtual environment, install the packages and export the four variables.
2. Upload a photo (**Manage files** > **Upload**), then write `vision.py` from the blocks above.
3. Run it and check that the description, the object list and `output.png` all appear.
4. Clean up: delete the image deployment when you finish, because image generation bills per image. Keep the chat deployment if you will use it again.

## Exam tips

- The OpenAI client from `get_openai_client()` calls the chat deployment for **vision** (`responses.create` with `input_image`); an OpenAI client on the resource's OpenAI v1 endpoint calls **image generation** (`images.generate`).
- A local image goes in as a **base64 data URL**; a generated image comes back as **base64** in `data[0].b64_json`.
- Ask for **JSON** when code must use the answer, and parse it safely.
- A blocked prompt raises a **400** error: catch it and explain it to the user.

## Key terms

- **vision.py**: a small script that sends an image in and gets an image out.
- **Data URL**: a string that embeds a file, such as `data:image/jpeg;base64,...`.
- **Structured output**: model output in a fixed format, such as JSON, that code can parse.
- **BadRequestError**: the OpenAI SDK's error for a 400 response, including blocked content.
