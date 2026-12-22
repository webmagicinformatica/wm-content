# Token pricing and context engineering: what you pay for and what you put in the window

Your team builds a help-desk assistant on a foundation model. It works well in testing. Then the first monthly bill arrives, and it is much larger than anyone planned. The cause is almost always the same: nobody counted the tokens. This lesson shows what you pay for when you call a model, how to estimate a monthly cost, and how to decide what goes into each request.

## What you pay for: tokens

Most foundation models on a managed service such as Amazon Bedrock are priced **per token**, not per request. A token is a small piece of text, often part of a word. Every call has two kinds of token:

- **Input tokens**: everything you send. That includes the system instructions, any documents or retrieved chunks, the chat history, tool results and the user's question.
- **Output tokens**: everything the model generates in its reply.

Input and output tokens are counted and priced **separately**. On most models an output token costs more than an input token, so long answers add up quickly. Prices differ by model and Region and they change, so always check the current Amazon Bedrock pricing page. Some pages quote prices per 1,000 tokens and others per 1 million tokens, so check the unit before you calculate.

## What drives cost and latency

The same three factors drive both your bill and how long users wait (latency):

| Factor | Effect on cost | Effect on latency |
|---|---|---|
| Prompt length | More input tokens to pay for | The model takes longer to read the input before the first word appears |
| Response length | More output tokens to pay for | The model writes one token at a time, so a longer answer takes longer to finish |
| Model size | Larger models usually cost more per token | Larger models are usually slower |

Two practical results follow. First, setting a sensible maximum output length protects both cost and speed. Second, a smaller model is often the better choice for simple tasks such as short summaries or classification.

## A worked estimate

The formula is simple:

**monthly cost = requests per day x tokens per request x days ÷ 1,000 x price per 1,000 tokens**, worked out separately for input and output and then added together.

Say the help-desk assistant handles 1,000 requests a day. Each request sends 1,500 input tokens and gets back 300 output tokens. These numbers are illustrative. This short Python script does the token arithmetic for a 30-day month:

```python
requests_per_day = 1000
input_tokens = 1500
output_tokens = 300
days = 30

input_k = requests_per_day * input_tokens * days / 1000
output_k = requests_per_day * output_tokens * days / 1000
print(input_k, output_k)  # 45000.0 9000.0

# monthly cost = input_k * input price per 1,000 tokens
#              + output_k * output price per 1,000 tokens
```

It prints `45000.0 9000.0`. That is 45,000 units of input and 9,000 units of output, where each unit is 1,000 tokens. Multiply each by its price per 1,000 tokens from the current pricing page and add the two. In this example the input count is five times the output count, so the prompt is a good place to look for savings.

## Prompt caching

Many applications send the same long opening in every request: a system prompt, a policy document or a set of examples. Only the question at the end changes. **Prompt caching** lets a supported model store that repeated prefix after it first processes it. Later requests that start with the exact same prefix read it from the cache, which costs less and returns faster.

To benefit from it:

- Put the stable content first and the changing content (the user's question) last.
- Keep the prefix identical between requests; a small change breaks the match.
- Expect the cache to expire if it is not used for a while.

Not every model supports prompt caching, and cached tokens have their own pricing. Check the current Amazon Bedrock documentation for supported models and details.

## Context engineering: packing the suitcase

The context window is the amount of text a model can consider in one request. **Context engineering** is the work of deciding what goes into that window for each request, and what stays out.

Think of the window as a suitcase with a weight limit: pack what the trip needs, not your whole wardrobe. The usual items are:

- **Instructions**: the role, the rules and the output format.
- **Retrieved chunks**: only the few pieces of your documents that match the question (this is what retrieval-augmented generation, or RAG, supplies).
- **Conversation history**: the recent turns, or a short summary of older ones.
- **Tool results**: data returned by tools or APIs, trimmed to the fields the model needs.
- **Examples**: a few samples of the answer you want, when they help.

Anything that doesn't help the answer should stay out. Extra text costs tokens, slows the response and can distract the model from what matters.

| Overpacked context | Well-packed context |
|---|---|
| The whole manual pasted into every request | The top few relevant chunks |
| The full chat history every time | Recent turns plus a summary |
| Raw tool output | Only the fields needed |
| More tokens, slower, noisier | Fewer tokens, faster, focused |

Good context engineering and prompt caching work together: a stable, well-chosen prefix at the start of the window is exactly what caching can reuse.

## Try it

This uses a few tokens of a small model and costs a fraction of a cent.

1. Sign in to the AWS console and set the Region to US East (N. Virginia) us-east-1.
2. Open Amazon Bedrock and go to the chat playground (the exact menu path can change; check the current documentation). Choose Amazon Nova Micro. Request model access first if the console asks.
3. Ask: "Write a 100-word description of a reusable water bottle." Open the model metrics and note the input tokens, output tokens and latency.
4. Ask for the same description in 300 words. Compare the output tokens and latency with the first answer.
5. Use the formula above with the current pricing page to estimate 1,000 such requests a day for a month, for both lengths.
6. Clean up: nothing to clean up. Playground chats keep no resources.

## Exam tips

- Input and output tokens are priced separately, and output tokens usually cost more. Longer requested responses raise both cost and latency.
- To lower cost, look for answers that send fewer tokens, cap the output length, use a smaller model for simple tasks, or use prompt caching.
- Prompt caching fits a scenario where the same long prefix (system prompt, document, examples) is repeated across requests on a supported model.
- Context engineering means choosing what goes into the context window: instructions, retrieved chunks, history and tool results, leaving out what doesn't help.
- A cost estimate is requests x tokens per request x price per token unit; read the unit on the pricing page.

## Key terms

- **Token**: a small unit of text, often part of a word, that models read, write and bill by.
- **Input tokens**: the tokens you send in a request.
- **Output tokens**: the tokens the model generates in reply.
- **Latency**: how long the user waits for a response.
- **Prompt caching**: storing a repeated prompt prefix so later requests reuse it at lower cost and latency.
- **Context window**: the maximum amount of text a model can consider in one request.
- **Context engineering**: choosing what to put in the context window, and what to leave out, for each request.
