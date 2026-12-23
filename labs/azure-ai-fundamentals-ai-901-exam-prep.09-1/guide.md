# Lab: Describe an image and generate one in Foundry and in Python

**Goal:** ask your gpt-5.4-mini deployment about a photo in the playground, deploy a text-to-image model and generate a picture in the images playground, then write `vision.py` in Azure Cloud Shell to describe a local image and save a newly generated image as `output.png`.

**Where and cost:** your own Azure subscription: the Microsoft Foundry portal (https://ai.azure.com) and Python in Azure Cloud Shell, in your browser. About 25 minutes. Chat tokens for a few images cost a cent or two. Image generation is billed per image, so generate only a few, and delete the image deployment at the end. Check the model card for current pricing.

**Before you start:** you need the Foundry project and gpt-5.4-mini deployment from the earlier labs (use your own deployment name wherever this lab says `gpt-5.4-mini`). Download the sample images from https://microsoftlearning.github.io/mslearn-ai-fundamentals/data/images.zip to your computer and extract them, or use any photo of computer hardware you own.

## 1. Describe an image in the playground

1. In https://ai.azure.com, open your project, select **Build** > **Models** and open your `gpt-5.4-mini` deployment in the playground.
2. In **Instructions**, enter:

   ```text
   You are an AI assistant that helps people identify vintage computer hardware.
   ```

3. Select the **Upload image** button next to the chat box (an image or attachment icon) and choose one of the sample images.
4. Type `What can you tell me about this?` and send it. Expect a description of the hardware in the photo, such as what it is and roughly when it was made.

## 2. Deploy an image model and generate a picture

1. Select **Build** > **Models**, then **Deploy a base model** (or open the model catalog).
2. Filter the list: **Collections**: **Direct from Azure**; **Inference tasks**: **Text to image**.
3. Select an available image model, for example **gpt-image-1-mini**, and select **Deploy** with the default settings. If a model needs an access request or shows no quota in your region, choose another one from the filtered list. Note the **deployment name**.
4. The images playground opens. In the prompt box, enter `A vintage PC with a CRT monitor.` Leave the size at its default (for example 1024x1024) and the number of images at 1, then select **Generate**.
5. After a few seconds, the picture appears. Optional: select **View code** to see the `images.generate` sample.

## 3. Describe a local image from Python

1. In a new tab, open https://portal.azure.com and select the **Cloud Shell** icon in the top bar. Choose **Bash**.
2. Create a folder, a virtual environment and install the packages:

   ```bash
   mkdir -p ~/vision-app && cd ~/vision-app
   python3 -m venv .venv
   source .venv/bin/activate
   pip install "azure-ai-projects>=2.3.0" azure-identity openai
   ```

   The prompt starts with `(.venv)` and pip ends with `Successfully installed ...`.
3. Download the sample images into Cloud Shell and list them:

   ```bash
   curl -sL -o images.zip https://microsoftlearning.github.io/mslearn-ai-fundamentals/data/images.zip
   unzip -o -q images.zip
   find . -name "*.png" -o -name "*.jpg" | grep -v .venv
   ```

   You see the image file names. Pick one for the next steps. (To use your own photo instead, select **Manage files** > **Upload** in the Cloud Shell toolbar.)
4. Set the environment variables. Copy the **Project endpoint** and the **Azure OpenAI endpoint** from your project's **Home** page and use your own deployment names:

   ```bash
   export PROJECT_ENDPOINT="https://<your-resource>.services.ai.azure.com/api/projects/<your-project>"
   export MODEL_DEPLOYMENT="gpt-5.4-mini"
   export IMAGE_DEPLOYMENT="<your-image-deployment-name>"
   export OPENAI_ENDPOINT="https://<your-resource>.openai.azure.com/openai/v1/"
   ```

   The chat call goes through the project endpoint. Image generation uses the Azure OpenAI v1 endpoint, as Microsoft's image samples do; it signs in with your Azure account too, so no key is needed.

5. Create `vision.py` (or run `code vision.py` and paste the Python part):

   ```bash
   cat > vision.py <<'EOF'
   import base64, mimetypes, os, sys
   from azure.ai.projects import AIProjectClient
   from azure.identity import DefaultAzureCredential
   from openai import BadRequestError

   project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                             credential=DefaultAzureCredential())
   client = project.get_openai_client()

   path = sys.argv[1]
   mime = mimetypes.guess_type(path)[0] or "image/png"
   with open(path, "rb") as f:
       data_url = f"data:{mime};base64," + base64.b64encode(f.read()).decode("utf-8")

   response = client.responses.create(
       model=os.environ["MODEL_DEPLOYMENT"],
       instructions="You are an AI assistant that helps people identify vintage computer hardware.",
       input=[{"role": "user", "content": [
           {"type": "input_text", "text": "What can you tell me about this?"},
           {"type": "input_image", "image_url": data_url},
       ]}],
   )
   print("Description:", response.output_text)
   EOF
   ```

6. Run it with your chosen file, for example:

   ```bash
   python3 vision.py ./<folder>/<image-name>.png
   ```

   Expect `Description:` followed by a paragraph about the hardware.

**If it fails:** 401 or 403 means your account needs the **Foundry User** role: in the Azure portal, open the Foundry resource in `rg-ai901-labs` > **Access control (IAM)** > **Add** > **Add role assignment** > **Foundry User** > add your account > **Review + assign**, wait a few minutes and retry. Assigning a role needs the **Owner** or **User Access Administrator** role on the resource or its resource group (**Contributor** isn't enough); if you created the subscription yourself, you are its Owner. 404 means a wrong endpoint or deployment name: check with `echo $PROJECT_ENDPOINT $MODEL_DEPLOYMENT`.

## 4. Generate and save an image from Python

1. Add the image generation part to the end of `vision.py`. It makes a second OpenAI client for the Azure OpenAI v1 endpoint, signed in with your account:

   ```bash
   cat >> vision.py <<'EOF'

   from azure.identity import get_bearer_token_provider
   from openai import OpenAI

   token_provider = get_bearer_token_provider(DefaultAzureCredential(),
                                              "https://cognitiveservices.azure.com/.default")
   image_client = OpenAI(base_url=os.environ["OPENAI_ENDPOINT"], api_key=token_provider)

   try:
       img = image_client.images.generate(
           model=os.environ["IMAGE_DEPLOYMENT"],
           prompt="A vintage PC with a CRT monitor",
           size="1024x1024",
       )
       with open("output.png", "wb") as f:
           f.write(base64.b64decode(img.data[0].b64_json))
       print("Saved output.png")
   except BadRequestError as err:
       print("The request was refused:", err.message)
   EOF
   ```

2. Run it again with the same image file. Expect the description, then `Saved output.png` after up to a minute. A 404 here usually means `OPENAI_ENDPOINT` or `IMAGE_DEPLOYMENT` is wrong: the endpoint must end in `/openai/v1/`.
3. Check the file exists: `ls -l output.png` shows a file of several hundred kilobytes or more.
4. In the Cloud Shell toolbar, select **Manage files** > **Download**, enter `vision-app/output.png` and select **Download**. Open the file on your computer.

## Check your work

You are done when:

- the playground described your uploaded image;
- the images playground generated a picture from `A vintage PC with a CRT monitor.`;
- `vision.py` printed a description of a local image and saved `output.png`, which you downloaded and opened.

## Clean up

- Delete the image model deployment, because image generation bills per image: **Build** > **Models**, select the image deployment, then **Delete**.
- Keep the `gpt-5.4-mini` deployment and the project for the next labs.
- Optional: remove the Cloud Shell folder with `rm -rf ~/vision-app`.
