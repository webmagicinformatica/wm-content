# Text analysis techniques: keywords, entities, sentiment and summarisation

An online shop receives five thousand product reviews a week. Nobody can read them all, yet the team wants to know what customers talk about, whether they're happy, which products and places they mention, and whether anyone posted a phone number by mistake. Each of those questions has a name in **text analysis**, also called natural language processing (NLP). Knowing the names, and what each technique returns, is most of what you need to recognise them in a scenario.

We'll use one review throughout:

> "I bought the Aurora X2 laptop in Pune on 3 March. The battery easily lasts a full day, but the keyboard feels cheap. Call me on 555-0100 if you need details. Overall I'm happy with it."

## Language detection

**Language detection** tells you which language a text is written in, with a **confidence score** between 0 and 1. For the review: English, confidence close to 1. It is often the first step, so the text can be routed to the right model, translator or team.

## Key phrase (keyword) extraction

**Key phrase extraction** returns the main talking points: "Aurora X2 laptop", "battery", "full day", "keyboard". Across thousands of reviews, counting key phrases shows what customers talk about most.

The classic statistical ideas behind it:

- **Tokenisation**: split the text into words or word pieces (tokens).
- **Stop words**: drop very common words such as "the", "and" and "is", which carry little meaning.
- **Frequency and TF-IDF**: a word that appears often in one text (term frequency) but rarely across all texts (inverse document frequency) is probably important to that text. TF-IDF multiplies the two.

## Entity detection

**Named entity recognition (NER)** finds and labels things in the text:

| Entity | Category |
|---|---|
| Aurora X2 | Product |
| Pune | Location |
| 3 March | DateTime |
| a full day | DateTime (duration) |

Other common categories are **Person**, **Organization** and **Quantity** (numbers, percentages, dimensions). **Entity linking** goes one step further: it connects an entity to a known reference, such as a Wikipedia article, so "Pune" is linked to the city and not to something else with the same name.

## PII detection and redaction

**PII detection** finds personally identifiable information: names, phone numbers, email addresses, street addresses, ID numbers. **Redaction** masks it, so the review can be stored or shared safely:

> "... Call me on ******** if you need details ..."

Each detected item comes with its category (for example PhoneNumber) and a confidence score. Organisations use this to meet privacy rules before they store or analyse text.

## Sentiment analysis and opinion mining

**Sentiment analysis** classifies text as **positive**, **negative**, **neutral** or **mixed**, with scores for each label. It works per sentence and for the whole document. The review is **mixed** overall: the battery sentence is positive and the keyboard part negative.

**Opinion mining** (aspect-based sentiment) goes deeper. It finds the **target** of an opinion and the **assessment** of it:

- target "battery", assessment "lasts a full day": positive;
- target "keyboard", assessment "feels cheap": negative.

That tells the product team exactly what to fix, which an overall score can't.

## Summarisation

**Summarisation** shortens a long text. There are two kinds:

| Extractive | Abstractive |
|---|---|
| Picks the most important **existing sentences** | Writes **new sentences** that capture the meaning |
| Wording comes straight from the source | Wording is generated, like a person's summary |
| Example: "The battery easily lasts a full day, but the keyboard feels cheap." | Example: "A happy customer praises the battery life but finds the keyboard flimsy." |

Extractive keeps the exact wording, which helps when the source must be quoted. Abstractive reads more naturally but can shift the meaning, so check it.

## Matching a technique to a need

| The business wants to... | Technique |
|---|---|
| route messages to the right language team | language detection |
| see what customers talk about most | key phrase extraction |
| find which products, places and dates are mentioned | entity detection |
| remove phone numbers before storing reviews | PII detection and redaction |
| know how customers feel, and about what | sentiment analysis and opinion mining |
| give managers a two-line version of long feedback | summarisation |

## Try it

1. Write a short review of something you own, mentioning a place, a date and one good and one bad feature.
2. Mark it by hand: the language, three key phrases, the entities with their categories, any PII, the overall sentiment and the sentiment per feature.
3. Write an extractive summary (copy one sentence) and an abstractive one (your own words).
4. Keep your answers: you can compare them with a service's results when you try Azure Language.

## Exam tips

- "What do customers talk about" is **key phrase extraction**; "which people, places, dates" is **entity detection**.
- **Mixed** sentiment means positive and negative parts in one text; **opinion mining** ties sentiment to a specific aspect.
- **Extractive** summaries copy sentences; **abstractive** summaries write new ones.
- "Remove phone numbers before storing" is **PII redaction**, not entity linking.
- Clue words like "most important words" or "TF-IDF" point to keyword extraction.

## Key terms

- **Language detection**: identifying a text's language, with a confidence score.
- **Key phrase extraction**: finding the main talking points of a text.
- **Named entity recognition (NER)**: finding and categorising entities such as people, places and dates.
- **Entity linking**: connecting an entity to a known reference.
- **PII**: personally identifiable information.
- **Opinion mining**: sentiment for each aspect (target) of a text.
- **Extractive / abstractive summary**: a summary that selects sentences / writes new ones.
- **TF-IDF**: a score for how important a word is to one text compared with a whole collection.
