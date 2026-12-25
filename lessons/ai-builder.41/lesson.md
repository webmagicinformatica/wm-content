# A simple front end people will use: Streamlit, React and chat UX

Your API streams good answers. Then a support agent opens it on a phone, sees a wall of text with no sources, can't tell whether it is still thinking, and goes back to the old way. The front end decides whether people trust and use what you built.

## Two kinds of front end

| | Streamlit or Gradio | React (for example Next.js) |
|---|---|---|
| Language | Python only | JavaScript or TypeScript |
| Effort | A working chat page in a few dozen lines | A real web project |
| Design | The framework's look | Your own design and brand |
| Routing and login | Basic | Full control: your routes and your auth |
| Best for | Internal tools, demos, evaluation reviews | Customer-facing products |

**Streamlit** and **Gradio** let a Python developer build a chat page without writing HTML. Streamlit has chat elements (`st.chat_message`, `st.chat_input`) and `st.write_stream`, which draws text as a generator yields it. That makes it a good fit for a team tool or a demo for stakeholders.

For a product your customers use, a **React** front end, for example with Next.js, gives you your own design, routing, authentication and accessibility. It calls the same streaming API: it opens the stream with `fetch`, reads the server-sent events and appends each token to the message on screen.

Either way, the front end talks only to **your** API. It never holds the model provider's key.

## Chat UX that builds trust

People trust an assistant that shows its work and admits its limits.

- **Streaming text**: the first words appear quickly, so users know something is happening.
- **Sources with links**: each answer lists the pages it used, so people can check.
- **A clear "AI-generated" label** on answers, so nobody mistakes them for a person's reply.
- **Stop and retry buttons**: stop a long or wrong answer; try again without retyping.
- **Feedback**: a thumbs up or down on every answer, with an optional comment.

## Handle the unhappy paths

Most chat demos only show the happy path. Real users meet the others:

- **Loading**: show a typing indicator until the first token arrives.
- **Errors**: a short, human message ("Something went wrong. Try again.") and a retry button; never a raw stack trace.
- **Empty or "I don't know" answers**: say so plainly and suggest what to do next.
- **Hand-off to a human**: a visible "Talk to a person" link, especially after a thumbs down or a second retry.

## Phones first

Most of your users will read answers on a phone. Keep the input box at the bottom where thumbs reach it, use readable text sizes, let long lines wrap, and make sure nothing scrolls sideways: code blocks and tables need their own scroll area or a wrap. Test on a real phone or the browser's device mode before you ship.

## Feedback with the request id

A thumbs down is only useful if you can find what happened. The API returns a request id with every answer (in a header or the final stream event). The front end sends that id with the feedback. Later you can open the trace for that exact request, see the retrieved chunks and the prompt, and add the case to your evaluation set.

## Worked example: a Streamlit chat page

```python
import json
import os

import httpx
import streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")
HEADERS = {"X-API-Key": os.getenv("APP_API_KEY", "")}   # read on the server; never sent to the browser
st.title("TrailMart Copilot")

if q := st.chat_input("Ask about orders, returns or delivery"):
    st.chat_message("user").write(q)
    with st.chat_message("assistant"):
        def tokens():
            with httpx.stream("GET", f"{API}/ask/stream", params={"q": q},
                              headers=HEADERS, timeout=60) as r:
                event = "message"
                for line in r.iter_lines():
                    if line.startswith("event: "):
                        event = line[7:]                       # meta, done or error
                    elif line.startswith("data: "):
                        if event == "message":
                            yield json.loads(line[6:])["t"]    # a text piece
                        event = "message"
        st.write_stream(tokens())
        st.caption("AI-generated. Check the sources.")
```

This page streams the answer and labels it. A fuller version, which you build in the lab, also reads the final event for sources and the request id, and adds thumbs up and down buttons.

## Try it

1. Install Streamlit and httpx in a virtual environment.
2. Save the example as `app.py`, pointing `API` at any streaming endpoint you have running.
3. Run `streamlit run app.py`, ask a question and watch the answer stream.
4. Open your browser's device mode at a phone width and check that nothing scrolls sideways.
5. Clean up: stop Streamlit with Ctrl+C.

## Common mistakes

- Calling the model provider directly from the browser with a real key.
- Showing answers with no sources and no AI label.
- No error state, so a failed request leaves a spinner forever.
- Feedback stored without a request id, so it can't be traced.
- A layout tested only on a wide screen.

## Key terms

- **Streamlit / Gradio**: Python libraries for building simple web apps and demos.
- **Next.js**: a popular React framework for full web applications.
- **Hand-off**: passing a conversation from the assistant to a person.
- **Request id**: the id that links an answer, its trace and its feedback.
