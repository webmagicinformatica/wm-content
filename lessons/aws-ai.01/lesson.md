# AWS AI services for language and speech: Comprehend, Translate, Transcribe, Polly and Lex

A support team receives thousands of calls and messages every week, in several languages. Someone has to listen to the calls, read the messages, translate them and reply. AWS offers five ready-made services that handle much of this work. You do not need to train a model to use any of them.

## What pre-trained AI services are

Amazon Comprehend, Amazon Translate, Amazon Transcribe, Amazon Polly and Amazon Lex are **pre-trained AI services**. AWS has already trained the models behind them on large amounts of data, and AWS keeps them up to date.

- **You call an API.** You send text or audio and get a result back, such as a sentiment, a translation or a transcript.
- **No model training.** You do not train, tune or host anything, and you do not need machine learning skills. A developer who knows how to call an API can use them.
- **Pay per use.** You pay for what you process, and there are no servers to manage. The unit of billing differs by service, so check the current pricing page for each one.

| Service | Input and output | Typical task |
|---|---|---|
| Amazon Comprehend | Text in, insights out | Sentiment, entities, key phrases, PII |
| Amazon Translate | Text in, text in another language out | Translating messages and documents |
| Amazon Transcribe | Speech in, text out | Transcripts and captions |
| Amazon Polly | Text in, speech out | Voice prompts and audio versions of text |
| Amazon Lex | Conversation in, actions out | Chatbots and voice bots |

## Amazon Comprehend: understanding text

Comprehend is natural language processing (NLP) as a service. It reads text and finds:

- **Sentiment**: positive, negative, neutral or mixed.
- **Entities**: people, places, organisations, products, dates and more.
- **Key phrases**: the main talking points.
- **Language**: which language the text is written in.
- **PII** (personally identifiable information): names, phone numbers, addresses and similar personal data.

If you need your own categories, for example routing tickets to billing or shipping, **custom classification** helps. You supply labelled examples and Comprehend trains a custom model for you.

## Amazon Translate: between languages

Translate does **neural machine translation**: a deep learning model translates whole sentences with their context, not word by word. With **custom terminology** you tell it how to handle your brand names and product terms, so they come out the same in every language.

## Amazon Transcribe: speech to text

Transcribe turns speech into text. You give it a recording, or stream live audio, and you get a transcript back.

- **Speaker labels** show who said what in a conversation.
- **Custom vocabulary** teaches it your product names and technical words.
- **Call Analytics** is a version built for customer calls. It adds insights such as sentiment and call summaries. Check the current documentation for the full feature list.

## Amazon Polly: text to speech

Polly goes the other way: it turns text into lifelike speech. Its **neural voices** sound more natural than its older standard voices. With **SSML** (Speech Synthesis Markup Language) you can add pauses, stress a word or control how something is pronounced. Not every SSML tag works with every voice type, so check the documentation.

## Amazon Lex: conversations

Lex builds chatbots and voice bots. It uses the same kind of conversational technology that powers Alexa. You design a bot around two ideas:

- **Intent**: what the user wants to do, such as book an appointment or check an order.
- **Slots**: the pieces of information the bot must collect for that intent, such as a date and a time. Lex keeps asking until every required slot is filled.

For phone lines, Lex is often used with **Amazon Connect**, the AWS contact centre service, so callers can talk to a bot before they reach a person.

## Worked example: a multilingual call centre

A customer calls a support line and leaves a message in Spanish. The services work as a chain:

1. **Transcribe** turns the recording into Spanish text.
2. **Comprehend** reads that text and finds that the sentiment is negative, so the message is flagged as a priority.
3. **Translate** turns the message into English for the agent, who may not speak Spanish.
4. The agent writes a reply in English. **Translate** turns it back into Spanish.
5. **Polly** reads the Spanish reply aloud, so the customer hears the answer in their own language.

That is four services and a handful of API calls, with no model training anywhere in the chain.

The same calls from the AWS CLI look like this (the text is a made-up example):

```bash
aws comprehend detect-sentiment --language-code en --text "The delivery was late and nobody answered my emails."

aws translate translate-text --source-language-code en --target-language-code es --text "Your replacement will arrive tomorrow."

aws polly synthesize-speech --engine neural --voice-id Joanna --output-format mp3 --text "Your replacement will arrive tomorrow." reply.mp3
```

The first command returns JSON with `"Sentiment": "NEGATIVE"` and a score for each sentiment. The second returns JSON with a `TranslatedText` field in Spanish. The third saves an MP3 file called `reply.mp3`.

## Transcribe or Polly?

These two are the pair people mix up most. Remember the direction.

| | Amazon Transcribe | Amazon Polly |
|---|---|---|
| Direction | Speech in, text out | Text in, speech out |
| Tuning | Custom vocabulary | SSML for pauses and stress |
| Typical use | Meeting transcripts, captions | Voice prompts, audio versions of articles |

## Try it

These console tools keep no resources. You pay only small per-use charges; check the current pricing pages and your budget first.

1. Sign in to the AWS console and choose a Region where all three services are available, for example US East (N. Virginia).
2. Open **Amazon Comprehend** and choose **Real-time analysis**. Paste a short made-up review, such as `The delivery was late and nobody answered my emails.`, and choose **Analyze**. Look at the sentiment, entities and key phrases.
3. Open **Amazon Translate** and choose **Real-time translation**. Paste the same review and choose Spanish as the target language.
4. Open **Amazon Polly** and its **Text-to-Speech** page. Paste the Spanish text, pick a neural voice that speaks Spanish, and choose **Listen**.
5. Clean up: nothing to clean up, because real-time console analysis creates no resources. Menu names can change; if a page looks different, check the current documentation.

## Exam tips

- Match the input and output: text to insights is Comprehend, speech to text is Transcribe, text to speech is Polly.
- Words such as "intents", "slots" or "chatbot" point to Lex. Polly can speak, but it cannot run a conversation.
- "Detect PII in text" or "sentiment of reviews" points to Comprehend, not to a custom model.
- "Keep brand names consistent across languages" points to Translate custom terminology; "recognise product names in audio" points to Transcribe custom vocabulary.
- Pre-trained AI services need no ML expertise: if a scenario says the team has no data scientists, these services are a strong fit.

## Key terms

- **Pre-trained AI service**: a managed service with a model AWS has already trained; you call an API and pay per use.
- **Sentiment analysis**: deciding whether text is positive, negative, neutral or mixed.
- **Entity**: a named thing in text, such as a person, place or product.
- **PII**: personally identifiable information, such as names and phone numbers.
- **Neural machine translation**: translation by a deep learning model that uses the context of whole sentences.
- **Speaker labels**: marks in a transcript that show who said what.
- **SSML**: Speech Synthesis Markup Language, used to control how Polly speaks.
- **Intent and slot**: in Lex, what the user wants, and the details the bot must collect to do it.
