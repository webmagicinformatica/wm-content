# Gemini Enterprise Agent Platform: Model Garden, Agent Studio, AutoML and MLOps

A company has three AI projects running at once. The marketing team is testing prompts for product descriptions. The finance team wants a model that predicts which invoices will be paid late. The support team is building an agent that answers customer questions. If each team picks its own tools, the company ends up with three sets of security rules, three bills and no shared view of what is running.

**Gemini Enterprise Agent Platform**, or **Agent Platform** for short, is Google Cloud's answer: one platform for all of it. It was formerly called **Vertex AI**, so older material uses that name.

## What Agent Platform is

Agent Platform is Google Cloud's **unified platform to build, deploy, govern and optimise** machine learning (ML) models, generative AI apps and agents. "Unified" means the tools for each step share one place, one security model and one way to monitor what is running.

Its main parts:

| Part | What it is for |
|---|---|
| **Model Garden** | Find, try, tune and deploy models |
| **Agent Studio** | Design and test prompts and agents, then deploy them |
| **Agent Platform AutoML** | Train custom models on your own data with little or no code |
| **Custom training** | Train models with your own code, for full control |
| **MLOps tools** | Manage models over time: registry, monitoring, feature store, pipelines, evaluation |

## Model Garden: the catalogue of models

**Model Garden** is a catalogue of models you can try, tune and deploy:

- **Google's models**: **Gemini** for text, images, audio and video; **Gemma**, a family of open models; **Imagen** for images; **Veo** for video.
- **Partner models** from other AI companies.
- **Open models** that you can adapt and run yourself.

The benefit is **choice**: you pick the model that fits the task, cost and speed you need, without signing up with a different provider for each one. Models change often, so check Model Garden for the current list.

## Agent Studio: design and test

**Agent Studio** (formerly Vertex AI Studio) is a workspace in the Google Cloud console where you:

- write and test **prompts** against different models,
- adjust settings such as temperature and output length,
- ground answers in your data or in Google Search,
- design and test **agents**,
- and then **deploy** what works.

A product manager can try three versions of a prompt side by side, then hand the best one to engineers to put into production.

## AutoML and custom training

Not every AI problem is generative. Predicting late invoices, classifying support tickets or spotting faulty products in photos are often better solved with a **custom model trained on your own data**.

- **Agent Platform AutoML**: you provide labelled data, such as past invoices marked "paid on time" or "late", and AutoML trains and tunes a model with **little or no code**.
- **Custom training**: data scientists write their own training code for **full control** over the model.

A rule of thumb: start with AutoML when you have good labelled data and want results fast; move to custom training when you need control AutoML can't give you.

## MLOps: managing models over time

A model is not finished when it is deployed. Data changes, and quality can slip. **MLOps** (machine learning operations) is the practice of managing models through their life. Agent Platform provides:

- **Model Registry**: one place to store models and their **versions**, so you know which one is live and can roll back.
- **Model Monitoring**: watches live models for **drift**, when real data starts to differ from the training data and accuracy falls.
- **Feature Store**: keeps the **features** (the input values a model uses, such as "days since last payment") consistent between training and live use.
- **Pipelines**: automate repeatable steps, such as retraining every month.
- **Evaluation**: measures the quality of models and agents before and after launch.

Without these tools, a model can quietly get worse for months before anyone notices.

## Business value

- **One governed platform** from first experiment to production.
- **Enterprise security**: Google Cloud identity and access controls, and data protection.
- **Choice of models** without being locked to one.
- **Less waste**: shared tools, shared monitoring and one view of costs.

## A worked example

The three projects move onto Agent Platform:

1. **Marketing** tests prompts in **Agent Studio** with a fast, low-cost Gemini model from **Model Garden**, then deploys the best one.
2. **Finance** trains a late-payment model with **AutoML** on two years of labelled invoices, stores it in the **Model Registry** and turns on **Model Monitoring**.
3. **Support** designs its agent in Agent Studio and grounds it in the help centre.
4. A **Pipeline** retrains the finance model every quarter, and **evaluation** checks the support agent's answers each month.

All three share the same access controls, monitoring and billing.

## Try it

1. Open the Google Cloud console in a project you own and search for **Agent Platform**.
2. Open **Model Garden** and browse it. Find one Google model, one partner model and one open model.
3. Open **Agent Studio** and read the options for a new prompt, without running anything that costs money.
4. Clean up: nothing was created. If you enabled the Agent Platform API only for this, you can disable it in APIs & Services.

Consoles change. If a page has moved, check the current Agent Platform documentation.

## Exam tips

- "One platform to build, deploy and govern models, gen AI apps and agents" points to **Agent Platform**.
- "Choose among Google, partner and open models" points to **Model Garden**.
- "Train a custom model on our own labelled data with little or no code" points to **Agent Platform AutoML**.
- Drift points to **Model Monitoring**; versions point to **Model Registry**; consistent inputs point to **Feature Store**.

## Key terms

- **Agent Platform**: Google Cloud's unified AI platform (formerly Vertex AI).
- **Model Garden**: the catalogue of Google, partner and open models.
- **AutoML**: training a custom model with little or no code.
- **MLOps**: managing models through their life.
- **Drift**: when live data moves away from the training data and quality falls.
