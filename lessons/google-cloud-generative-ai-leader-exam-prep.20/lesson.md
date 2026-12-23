# Google AI Studio or Agent Studio: prototype fast, then run in production

On Friday afternoon, a product manager has an idea: an assistant that turns customer reviews into a weekly summary of complaints and praise. She wants to see if it works before she asks anyone for budget. Three months later, the same idea must run for the whole company, on real customer data, under the security team's rules.

Both moments use Gemini models, but they need different places to work. Google offers two: **Google AI Studio** for quick prototypes, and **Agent Studio** for production on Google Cloud.

## Google AI Studio: try ideas fast

**Google AI Studio** (aistudio.google.com) is a **free, browser-based** place to try Gemini models and prompts.

- Sign in with a **Google account**. No Google Cloud project setup is needed to start.
- Write a prompt, attach files and see the answer in seconds.
- Change **run settings** such as the model, temperature and output length, and turn on Grounding with Google Search.
- Get a **Gemini API key** and **code** for your prompt, so a developer can call it from an app.

It suits individual developers, students, start-ups and anyone testing an idea. Use **public or made-up data** when you experiment, and check the terms for how prompts on the free tier may be used. Free access and limits depend on your country and change over time, so check the current AI Studio pages. Its strength is speed: you can go from idea to working prompt in minutes.

## Agent Studio: build for production

**Agent Studio** is part of **Gemini Enterprise Agent Platform** and lives in the **Google Cloud console**. It uses the same Gemini models, but inside your organisation's Google Cloud project, built to **build and deploy production-ready gen AI apps and agents at scale**.

What Agent Studio adds:

| Need | What Agent Studio provides |
|---|---|
| Who can use it | **Google Cloud IAM** (Identity and Access Management) controls who can use which models and data |
| Data protection | Enterprise data protection under Google Cloud's terms |
| Where data lives | **Data residency**: choose the regions where data is stored and processed |
| Capacity | **Quotas** you manage, and options for more capacity |
| Reliability | **Service level agreements** (SLAs): written uptime commitments |
| Your data | Integration with your cloud data, such as BigQuery and Cloud Storage |
| Operations | **Monitoring** and logging alongside your other Google Cloud services |

It also connects to the rest of Agent Platform: Model Garden, evaluation, agents and MLOps tools. These are what a security team and an operations team ask about before anything goes live.

## A common path

Many teams use both, one after the other:

1. **Prototype in AI Studio**: test the idea with made-up data, and refine the prompt.
2. **Show the value**: share the results with the people who decide on budget.
3. **Move to Agent Studio**: recreate the prompt in your company's Google Cloud project, connect real data, and set access, region and monitoring.
4. **Run in production** on Agent Platform, with an SLA and the security team's approval.

The prompt and model carry over. What changes is the environment around them.

## Exam clue words

| Clue in the question | Answer |
|---|---|
| "Quick prototype", "individual developer", "free", "try a prompt", "get an API key" | **Google AI Studio** |
| "Enterprise", "governance", "scale", "production", "data residency", "IAM", "SLA" | **Agent Studio** on Agent Platform |

## A worked example

The product manager opens **AI Studio** on Friday. She pastes twenty made-up reviews and writes a prompt: "Group these reviews into complaints and praise, and list the top three of each." She lowers the temperature for more consistent results and gets code for her developer. The demo convinces her director.

The team then moves to **Agent Studio** in the company's Google Cloud project. IAM limits access to the customer insights team, data stays in the company's chosen region, real reviews come from BigQuery, and monitoring tracks errors and usage. The weekly summary now runs for the whole company.

## Try it

1. Open Google AI Studio at aistudio.google.com with a personal Google account.
2. Write a prompt that summarises five made-up product reviews into complaints and praise.
3. Change the temperature in the run settings and compare two answers.
4. Look for the option to get code, and read what it shows, without creating an API key.
5. Write three things you would need before running this with real customer data. Compare them with the Agent Studio table above.
6. Clean up: delete the saved prompt if you don't want to keep it.

Menus change. If an option has moved, check the current AI Studio documentation.

## Exam tips

- **Google AI Studio**: free, quick prototyping with a Google account; API key and code.
- **Agent Studio**: production on Google Cloud, with IAM, data protection, data residency, quotas, SLAs and monitoring.
- The common path is prototype in AI Studio, then production with Agent Studio and Agent Platform.
- Read the clue words: "free, quick, individual" or "enterprise, governance, scale".

## Key terms

- **Google AI Studio**: a free, browser-based tool to try Gemini models and prompts.
- **Agent Studio**: the Agent Platform workspace for building production gen AI apps and agents.
- **Prototype**: an early version built to test whether an idea works.
- **Data residency**: choosing where data is stored and processed.
- **SLA**: a written commitment on a service's uptime.
