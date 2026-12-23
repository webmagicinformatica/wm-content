# Search for customers: Agent Search on your website and Google Search

A shopper visits an outdoor equipment website and types: "waterproof boots for wide feet, good for winter hiking, under my usual budget." A traditional keyword search looks for pages containing those exact words and returns a messy list, or nothing at all. The shopper leaves and buys somewhere else.

Search is often the first conversation a customer has with your business. If it understands what they mean, they find what they need. If it doesn't, they leave. Google Cloud offers two kinds of help here: **Agent Search** for your own content, and **Google Search** for fresh public information.

## Agent Search on your website or app

**Agent Search** is Google Cloud's managed search service on **Gemini Enterprise Agent Platform**. You may know it by its earlier name, **Vertex AI Search**. Here we look at it from the customer's side: search on your public website or app.

It works over **your own content**: your product catalogue, help centre articles, documents and media library. It offers:

- **Search by meaning**: it understands natural-language questions, not only exact keywords, so "boots for wide feet" finds the right products even if a page says "broad fit".
- **Recommendations**: "customers who viewed this also liked" suggestions and personalised lists.
- **Generative answers with citations**: a short answer written from your content, with links to the pages it came from, so customers can check the details.

Because answers come from your content, they stay current when the content changes. Update a returns policy page, and the answers follow after the content is indexed again.

## Use cases

| Industry | Use | Example |
|---|---|---|
| Retail | Product search and recommendations | A shopper describes what they need and gets matching products |
| Media | Content discovery | A viewer asks for "a short documentary about the ocean" |
| Any business | Self-service help centre, at any hour | A customer asks how to change a delivery address and gets a cited answer |

## Google Search and Grounding with Google Search

**Google Search** is where many customers already find you, before they ever reach your website. Your public content, product pages and help articles all help customers find you there.

Google Cloud also lets your own AI apps use Google Search: **Grounding with Google Search** connects a Gemini model's answers to **fresh public information from the web**. A model on its own only knows what it learned in training, up to its **knowledge cutoff**, so without grounding it might confidently give an answer that was true months ago but isn't today. Grounding lets it draw on current information and show the sources it used.

For example, a travel company's assistant can answer "Are there any strikes affecting trains in Italy this week?" with current public information and links, instead of an answer from old training data.

## Business value

- **Higher conversion**: customers who find what they want are more likely to buy.
- **Fewer support contacts**: good self-service answers mean fewer emails and calls.
- **Answers that stay current**: answers follow your content, or the public web, as it changes.
- **Trust**: citations let customers check where an answer came from.

## Choosing between them

| If the answer should come from... | Use |
|---|---|
| Your own catalogue, help centre or documents, for your customers | **Agent Search** |
| Fresh public facts from the web | **Grounding with Google Search** |

Many companies use both: Agent Search for product and policy questions, and Grounding with Google Search for news and current events around them.

## A worked example

The outdoor equipment retailer adds Agent Search to its website.

1. It connects its product catalogue and help centre articles.
2. The shopper types the boots question in plain words.
3. Agent Search returns waterproof, wide-fit winter boots, ranked by relevance, with recommendations for matching socks.
4. A short generative answer explains which two models suit winter hiking best, citing the product pages.
5. Later, the shopper asks the help centre about returns, and gets a cited answer from the returns policy.

Results the retailer would track: more searches that end in a purchase, and fewer "where is my order" and "how do I return" emails.

## Try it

1. Open Google AI Studio at aistudio.google.com with a personal Google account.
2. Ask a question about a recent public event with Grounding with Google Search turned off, then turn it on in the run settings and ask again.
3. Compare the two answers and look at the sources the grounded answer shows.
4. Clean up: nothing was created that needs removing.

Settings names change. If you can't find the grounding option, check the current Google AI Studio documentation.

## Exam tips

- "Search our own catalogue, help centre or documents for customers" points to **Agent Search**.
- "Answers need fresh public information" points to **Grounding with Google Search**.
- Agent Search offers search by meaning, recommendations and generative answers with citations.
- Business value: higher conversion, fewer support contacts, current answers.

## Key terms

- **Agent Search**: Google Cloud's managed search and recommendations over your own content (formerly Vertex AI Search).
- **Grounding with Google Search**: linking a model's answers to current public web information, with sources.
- **Knowledge cutoff**: the point after which a model has no training data.
- **Conversion**: a visitor taking the action you want, such as buying.
