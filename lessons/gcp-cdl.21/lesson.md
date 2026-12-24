# Choosing a Google Cloud AI solution: speed, effort, differentiation and skills

An insurance company has three AI ideas: transcribe calls to its contact centre, help staff find answers in thousands
of policy documents, and price policies more accurately than its competitors. A vendor offers to build all three from
scratch. That would take a year and a team the company doesn't have. A better approach matches each idea to the right
kind of solution: some can be used ready-made within weeks, and only one deserves a custom model. This lesson explains
the range of Google Cloud AI solutions, the considerations for choosing between them, and the benefits of Google
Cloud's AI offerings.

## The spectrum of solutions

From the least effort to the most:

1. **Ready-made AI agents and apps**: for example **Gemini Enterprise**, which gives employees agents and AI
   assistance connected to company data. Use it as it is.
2. **Pre-trained APIs**: ready models for common tasks, such as speech to text, translation, reading documents and
   understanding images. Call them from an application.
3. **Foundation models you prompt and ground**: large models such as **Gemini**, guided with prompts and connected to
   your own data (grounding) so answers use your information. Applications call these models, and the pre-trained
   models, through APIs, including the **Agent Platform API**.
4. **Models you tune**: adapt a foundation model with your own examples for a specialised style or task.
5. **Models you build**: train custom models on your data, for example with **AutoML** (little code) or fully custom
   training on **Agent Platform**.

## Five considerations

| Consideration | Ready-made end | Build-your-own end |
|---|---|---|
| **Implementation speed** | Days or weeks | Months |
| **Development effort** | Low | High |
| **Business differentiation** | Low: competitors can use the same | High: unique to you |
| **Technical expertise needed** | Little | Data scientists and ML engineers |
| **Choice and flexibility** | Less control | Full control |

There is no single right answer. Each use case sits somewhere on the spectrum.

## Buy what is common, build where it differentiates

- **Common tasks**, such as transcription, translation and reading invoices, are solved well by ready-made services.
  Building your own adds cost without advantage.
- **Differentiating tasks**, where **your data gives you an edge** and the result sets you apart from competitors,
  can justify tuning or building.

## Key benefits of Google Cloud's AI offerings

- **AI-optimised infrastructure**: TPUs and GPUs designed for training and running AI at scale.
- **An AI-ready data cloud**: BigQuery and related services, so models can use your data where it lives.
- **Model choice**: Google's own (first-party) models such as Gemini, plus open and partner models, available in
  **Model Garden**.
- **An all-in-one developer platform**: **Gemini Enterprise Agent Platform** (formerly Vertex AI) to build, tune,
  deploy, govern and monitor models and agents.
- **Pre-built agents and apps**: such as Gemini Enterprise, for value without development.

## Start with the problem, not the technology

Good AI projects start with a **business problem**, a **measurable goal** and the **data** available. The technology
choice comes after. "We need to cut the time agents spend searching for answers by half" leads to a clear solution;
"we need to use AI" does not.

## A worked example

| Insurance idea | Solution | Why |
|---|---|---|
| Transcribe contact-centre calls | Pre-trained speech-to-text API | Common task; ready in weeks |
| Find answers in policy documents | Gemini grounded on the documents, or Gemini Enterprise | Uses the company's own information without training a model |
| Price policies more accurately | Custom model on Agent Platform | Differentiating; the company's claims history is its edge |

## Try it

1. List three AI ideas for an organisation you know.
2. For each, decide: is it common or differentiating? How fast is it needed? What skills are available?
3. Place each on the spectrum, from ready-made to build-your-own.

## Exam tips

- Considerations: **speed, effort, differentiation, expertise, and choice and flexibility**.
- **Common task, fast, few ML skills** = ready-made agents, apps or **pre-trained APIs**.
- **Differentiating, with unique data** = tune or build, for example on **Agent Platform**.
- Google Cloud benefits: **AI-optimised infrastructure, AI-ready data, model choice, an all-in-one platform, pre-built
  agents**.

## Key terms

- **Pre-trained API**: a ready model for a common task, called from an application.
- **Foundation model**: a large model trained on broad data, adaptable to many tasks.
- **Grounding**: connecting a model to trusted data so its answers are based on it.
- **Tuning**: adapting a foundation model with your own examples.
- **Differentiation**: what sets a business apart from its competitors.
