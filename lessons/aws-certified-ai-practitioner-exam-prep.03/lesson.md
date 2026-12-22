# Neural networks, computer vision, NLP and agentic AI in plain words

A support ticket arrives with a blurry screenshot and an angry message. A tool reads the screenshot, understands the message, checks the user's account and drafts a reply. Several different kinds of AI are at work in that one ticket. This lesson gives you plain-English meanings for the core terms behind it, and shows how they fit together. You will meet these terms in many exam questions, often as clue words that point to the right answer.

## Algorithm and model

People often swap these two words, but they mean different things.

- An **algorithm** is the learning method. It is the recipe that looks at data and adjusts itself to find a pattern.
- A **model** is what that learning produces. It is the saved result, the learned pattern, that you send new inputs to.

A short way to remember it: the algorithm learns, and the model is what it learned. When you call a service to get a prediction, you are always talking to a model.

## Neural networks and deep learning

Many modern models are **neural networks**. A neural network is built from many simple units arranged in layers.

- Each unit takes some numbers in, weighs them and passes a result on to the next layer.
- On its own, one unit does very little.
- Stack many layers, train them on lots of examples, and the network learns patterns that no one wrote down by hand, such as the shape of a cat's ear or the tone of a sentence.

Training is the process of adjusting those weights until the network's outputs match the examples well.

**Deep learning** simply means machine learning with neural networks that have many layers. It needs a lot of data and computing power. In return, it handles images, sound and text well, which is why most modern vision and language systems use it.

## Two fields of AI: computer vision and NLP

Some AI terms describe a technique. Others describe a **field**, defined by the kind of data it works on.

| Field | Works with | Typical tasks | Example AWS services |
|---|---|---|---|
| Computer vision | Images and video | Recognising objects and faces, reading text in a photo, spotting unsafe content | Amazon Rekognition |
| Natural language processing (NLP) | Text and speech | Sentiment, translation, finding names in a document, speech to text | Amazon Comprehend, Amazon Translate, Amazon Transcribe |

Today, most systems in both fields are built with deep learning. The services in the table are covered in detail when we look at AWS AI services for language, speech and images.

## LLMs and generative AI

Most of the models above **predict** or **label** something: is this email spam, what is in this photo, is this review positive?

**Generative AI** is different: it creates new content, such as text, images, audio, code or video, in response to a prompt (the instruction or question you give the model).

A **large language model (LLM)** is a deep learning model trained on huge amounts of text. It writes by predicting the next piece of text, again and again, until the answer is complete.

An LLM is one kind of generative model. Every LLM is generative AI, but not all generative AI is an LLM: an image generator is generative too.

## Agentic AI

**Agentic AI** means a system that works toward a goal with less step-by-step direction from a person. It plans, uses tools and acts. A tool here is anything the system can call to do something outside the model, such as an account lookup, a search or an API (a way for one program to call another).

An agent works in a loop:

1. **Plan**: the model decides the next step toward the goal.
2. **Act**: it calls a tool.
3. **Observe**: it reads the tool's result.
4. Repeat until the goal is met, then reply.

A plain chatbot answers once. An agent keeps going, which is why you add limits and human approval for risky actions.

## How the terms nest

Think of circles inside circles:

- **AI** (outer circle): any technique that lets a machine do tasks that need human-like intelligence.
- **Machine learning (ML)**: inside AI. The system learns from data instead of following rules someone wrote by hand.
- **Deep learning**: inside ML. Machine learning with many-layered neural networks.
- **Generative AI**: inside deep learning. Models that create new content.

**Agentic AI** is not another circle. It is built on top of a model, usually an LLM, and wraps it in a loop of plan, act and observe. Computer vision and NLP are fields that sit inside AI and today mostly use deep learning.

## Worked example: one help-desk ticket

Go back to the ticket from the start. The goal is to fix the user's problem.

1. The agent's model plans a first step: look up the user's account.
2. It acts by calling an account lookup tool, then observes the result: the account is locked.
3. With that new fact, it plans again: find the unlock steps in the help-desk documents.
4. It drafts a reply for the user, and a person can approve it before it is sent.

In that one flow, reading text in the screenshot is computer vision, understanding the message is NLP, drafting the reply is generative AI from an LLM, and the plan, act, observe loop is agentic AI.

## Try it

This is a paper exercise. You need nothing but a notebook.

1. Write down five AI features you use: for example, photo search on your phone, an email spam filter, voice typing, a chat assistant that drafts text, and an assistant that books a meeting for you.
2. Next to each, note the data it works with: images, text, speech or numbers.
3. Mark its field: computer vision, NLP or neither.
4. Decide whether it predicts or labels something, or creates new content (generative AI).
5. Ask whether it plans and uses tools over several steps. If it does, mark it as agentic.
6. Draw the nested circles and place each feature in the smallest circle that fits it.
7. Clean up: nothing to clean up, because you created nothing in any account.

## Exam tips

- Learn the nesting order: AI contains ML, ML contains deep learning, and deep learning contains generative AI. Agentic AI is built on top of a model, not a wider circle.
- Watch the verbs. "Predict", "classify" or "label" point to classic ML; "create", "generate" or "draft" point to generative AI; "plan", "use tools" and "take actions toward a goal" point to agentic AI.
- Match the data to the field: images and video mean computer vision (Amazon Rekognition); text and speech mean NLP (Amazon Comprehend, Amazon Translate, Amazon Transcribe).
- The algorithm learns; the model is what it learned and what answers new inputs.
- An LLM is a deep learning model and a kind of generative AI, but generative AI also includes image, audio and video models.

## Key terms

- **Algorithm**: the method that learns a pattern from data.
- **Model**: the learned result that you send new inputs to.
- **Neural network**: layers of simple units that weigh their inputs and pass results on.
- **Deep learning**: machine learning with many-layered neural networks.
- **Computer vision**: the field of AI that works with images and video.
- **Natural language processing (NLP)**: the field of AI that works with text and speech.
- **Generative AI**: models that create new content from a prompt.
- **Large language model (LLM)**: a deep learning model trained on huge amounts of text that writes by predicting the next piece of text.
- **Agentic AI**: a system that plans, uses tools and acts toward a goal with less step-by-step direction.
- **Tool**: something an agent can call to act outside the model, such as a lookup or an API.
