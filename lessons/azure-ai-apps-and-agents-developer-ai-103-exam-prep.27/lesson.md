# Generating and editing video with Sora 2: reference media, remix and controls

The bike shop wants an eight-second clip for its home page: the new red city bike by a canal at sunrise, the camera moving slowly around it. Then marketing asks for the same clip in autumn colours. With **Sora 2** in Microsoft Foundry you can generate the clip from a prompt or a reference image, and change one thing about it with **remix**, without starting again.

## What Sora 2 does

**Sora 2** is OpenAI's video generation model, available in Foundry **in preview**. It supports:

- **text to video**: a prompt becomes a clip;
- **image to video**: a reference image becomes the first frame;
- **video to video**: a generated video is changed with a new prompt (remix);
- **audio**: clips can include sound, such as ambience or effects.

Because Sora 2 is in preview, features and limits can change: check the current documentation before you rely on a detail. Generation takes time, so every request is an **asynchronous job**: you create it, check its status, and download the result when it is ready.

## The job flow

You use the **OpenAI SDK** against your resource's **v1 endpoint** (`https://<resource>.openai.azure.com/openai/v1/`), with a Microsoft Entra token:

```python
import os, time
from openai import OpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

token = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(base_url=os.environ["OPENAI_V1_ENDPOINT"], api_key=token)

video = client.videos.create(
    model="sora-2",   # your deployment name
    prompt=("A red city bike parked by a canal at sunrise. Slow camera move around the bike. "
            "Soft light, calm water, birdsong."),
    size="1280x720",
    seconds="8",
)
while video.status not in ("completed", "failed"):
    time.sleep(10)
    video = client.videos.retrieve(video.id)

if video.status == "completed":
    client.videos.download_content(video.id, variant="video").write_to_file("canal.mp4")
else:
    print("Job failed:", video.error)
```

1. **`videos.create`** starts the job and returns its id with status `queued`.
2. **`videos.retrieve`** returns the current status: `queued`, `in_progress`, `completed` or `failed`. Poll every few seconds; don't poll in a tight loop.
3. **`download_content`** fetches the finished MP4.

## Reference media

To control the first frame, pass an image as **`input_reference`**:

```python
video = client.videos.create(model="sora-2", prompt="The camera slowly circles the bike.",
                             size="1280x720", seconds="8",
                             input_reference=open("bike_1280x720.jpg", "rb"))
```

The image should **match the video size**, here 1280 by 720 pixels; resize or crop a photo of a different size first, so the frame isn't distorted. This keeps your real product's look, colours and framing in the clip, instead of whatever the model imagines from the text.

## Editing with remix

**Remix** creates a new video from a finished one:

```python
autumn = client.videos.remix(video_id=video.id,
                             prompt="Change the colour palette to warm autumn tones.")
```

Remix keeps the original's **structure and camera motion** and applies your change. It works best with **one targeted change** per remix: a colour palette, the lighting, or one object. Several changes at once make the result drift further from the original. The remix is a new job: poll and download it the same way.

## Controls and limits

| Control | Values |
|---|---|
| `size` | `1280x720` (landscape) or `720x1280` (portrait) |
| `seconds` | `4`, `8` or `12` |
| Concurrency | Two jobs running at once in the preview |
| Retention | Jobs and their videos are kept for **24 hours**: download what you want to keep |
| Billing | Per second of generated video |

Some API versions also let you request several variants of one prompt; check the current documentation for what your deployment supports. Because billing is per second, test a new prompt at four seconds before you generate twelve. Prompts in English or other Latin-script languages tend to work best.

## Restrictions

Sora 2 refuses or blocks:

- **real people and public figures**;
- **copyrighted characters and music**;
- **input images that contain human faces**;
- content that is not suitable for people under 18.

For image to video, use product shots or scenes without people as the reference image.

The deployment's guardrails also apply to prompts. Design your app to handle a `failed` status or a blocked request with a clear message to the user.

## A worked example

The shop's job moves from `queued` to `in_progress` to `completed`, and `canal.mp4` shows the bike by the canal with the camera circling it. A remix with "Change the colour palette to warm autumn tones" produces a second clip with the same framing and the same camera move, in oranges and browns. Both are downloaded the same day, before the 24-hour limit.

## Try it

1. Deploy `sora-2` in a region that offers it (check the model card), and set `OPENAI_V1_ENDPOINT`.
2. Run the job flow with a short prompt, four seconds and landscape size.
3. Remix the result with one change, such as the lighting.
4. Download both clips and compare the camera motion.
5. Clean up: delete the Sora deployment when you're done; generated jobs expire after 24 hours.

## Exam tips

- Video generation is **asynchronous**: `videos.create`, poll `videos.retrieve`, then `download_content`.
- "Start the clip from our product photo" points to **`input_reference`**, sized to match the video.
- "Change only the colours and keep the camera motion" points to **`videos.remix`** with one targeted change.
- "Video from last week is gone" points to the **24-hour** retention: download results promptly.
- Prompts with **real people** or **copyrighted characters**, and input images with **faces**, are refused.

## Key terms

- **Sora 2**: OpenAI's video generation model, in preview in Foundry.
- **Asynchronous job**: a request that runs in the background and is checked by status.
- **input_reference**: an image used as the first frame of a video.
- **Remix**: a new video made from a finished one with a targeted change.
- **Polling**: checking a job's status repeatedly until it finishes.
