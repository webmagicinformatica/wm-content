# Picking the right AWS AI service: the AIF-C01 service-matching drill

A question describes scanned insurance claim forms. The options are Amazon Comprehend, Amazon Textract, Amazon Rekognition and Amazon Transcribe. All four "read" something, so all four look possible. Questions like this appear in every exam domain. They reward one habit: find the clue word in the task, then match it to the one service built for that job.

## The method: clue, match, eliminate

1. **Find the clue word.** The business story is long, but the clue is short. It is what goes in (text, a scanned document, audio, a photo, API calls) and what should come out.
2. **Match it to the service built for that job**, not to a service that is merely related.
3. **Eliminate** options that work on a different kind of input, such as audio when the task is about documents.
4. **Re-read the last sentence.** Phrases such as "least effort", "no machine learning skills" or "for an audit" often decide between two close options.

## The most-confused pairs

| Pair | Choose the first for | Choose the second for |
|---|---|---|
| Comprehend vs Textract | text you already have: sentiment, entities, key phrases, language, personal data (PII) | text, forms (key-value pairs) and tables from scanned documents |
| Transcribe vs Polly | speech to text, such as call recordings to transcripts | text to lifelike speech |
| Lex vs Bedrock Agents | chatbots and voice bots built on intents (what the user wants) and slots (details the bot collects) | a foundation model that plans several steps, calls tools through action groups and uses a knowledge base |
| Rekognition vs Textract | photos and video: labels, faces, content moderation, text in images | documents: forms and tables |
| Bedrock vs SageMaker AI | foundation models through one managed API, no servers, pay per token | building, training, tuning and hosting your own models with full control |
| CloudTrail vs Config | who called which API, and when | how resources are configured, checked against rules |
| Macie vs Inspector | sensitive data such as PII in Amazon S3 | software vulnerabilities in workloads |

Two memory aids: Polly is the service that talks. Sensitive data means Macie; vulnerabilities mean Inspector.

When a team has no machine learning skills and wants a generative AI feature quickly, Bedrock usually wins. When the question stresses full control over training, choose SageMaker AI.

## Keyword to service table

| Clue in the task | Service |
|---|---|
| translate text between languages | Amazon Translate |
| recommendations from user clicks or purchases | Amazon Personalize |
| open or pre-trained models to deploy or fine-tune | SageMaker JumpStart |
| answers from your own documents, with citations (RAG) | Bedrock Knowledge Bases |
| block topics, mask PII in a generative AI app | Bedrock Guardrails |
| agents in code / running agents at scale | Strands Agents / Amazon Bedrock AgentCore |
| labeling training data | SageMaker Ground Truth |
| no-code machine learning | SageMaker Canvas |
| bias metrics, explainability | SageMaker Clarify |
| drift in production | SageMaker Model Monitor |
| intended use and limits of a model | SageMaker Model Cards |
| AWS compliance reports, such as SOC reports | AWS Artifact |
| encryption keys | AWS KMS |
| reach a service from a VPC without the public internet | AWS PrivateLink |
| store API keys and credentials | AWS Secrets Manager |
| best-practice checks for cost and security | AWS Trusted Advisor |

## Multiple-response questions

Some questions have two or more correct answers out of five or more options, and the question tells you how many to choose.

- Count how many to choose before you start.
- Treat each option as its own true or false statement about the scenario. Don't let one strong option pull a weaker one in with it.
- Unanswered questions count as wrong and there is no penalty for guessing, so never leave one blank.

## Out-of-scope services as distractors

The exam guide lists services that are out of scope, for example Amazon GuardDuty, AWS Security Hub, AWS WAF, AWS Shield, Amazon Cognito and AWS X-Ray. If an option names one of them, treat it as a likely distractor and check the other options first. The list can change, so check the current exam guide.

## Worked example

*An insurer receives thousands of scanned claim forms each week. It needs the policy number, the claim amount and a table of damaged items from each form, with the least effort. Which service should it use?*

- **Clue:** scanned forms, key-value fields and a table. That is document extraction.
- **Match:** Amazon Textract extracts forms and tables from scanned documents.
- **Eliminate:** Comprehend analyses text you already have. Rekognition is for photos and video. Transcribe works on audio.
- **Last sentence:** "least effort" confirms a pre-trained AI service, not a custom SageMaker AI model.

## Ten rapid-fire scenarios

1. Find whether thousands of product reviews are positive or negative. **Comprehend** (clue: sentiment).
2. Pull fields and tables from scanned loan applications. **Textract** (forms, tables).
3. Turn recorded support calls into searchable text. **Transcribe** (speech to text).
4. Read order updates aloud on a phone line. **Polly** (text to speech).
5. A bot that books appointments and collects a date and time. **Lex** (intents, slots).
6. An assistant that checks an order, then raises a return in several steps. **Bedrock Agents** (plan, call tools).
7. Flag unsafe images that users upload. **Rekognition** (content moderation).
8. A shop wants product suggestions based on each customer's clicks. **Personalize** (recommendations).
9. A help-desk assistant must mask phone numbers in its answers. **Bedrock Guardrails** (mask PII).
10. An auditor asks for an AWS compliance report, such as a SOC report. **AWS Artifact** (compliance report).

## Try it

1. Cover the right-hand column of the keyword table and the pairs table.
2. Read each clue, say the service aloud, then uncover and check.
3. Write one short scenario of your own for each of the seven confused pairs.
4. Answer your scenarios again the next day and add any pair you missed to your gap list.

## Exam tips

- Decide the input first: text, document, audio, photo, API calls or resource settings. The input usually separates the confused pairs.
- "Who did it and when" points to CloudTrail; "how is it configured" points to AWS Config.
- "No machine learning skills" or "no infrastructure" points to Amazon Bedrock or a pre-trained AI service, not a custom SageMaker AI model.
- In multiple-response questions, count first, then judge each option on its own.
- An out-of-scope service in the options is a likely distractor, but still read the task.

## Key terms

- **Clue word**: the short phrase in a scenario that names the input and the wanted output.
- **Distractor**: a plausible wrong option.
- **Multiple response**: a question with two or more correct answers out of five or more options.
- **Intent and slot**: in Amazon Lex, what the user wants and the details the bot collects.
- **Action group**: in Bedrock Agents, the tools an agent can call.
