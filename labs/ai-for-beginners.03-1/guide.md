# Lab: Fix a weak prompt with the four parts and examples

## Goal

You will take a weak prompt, rewrite it with the four parts (role, task, context and format), then add three examples of the tone you want. You compare the three answers and save the best prompt as a reusable template in your "AI notes".

## Where and cost

- **Where:** your web browser and one of the assistants you set up earlier.
- **Time:** about 15 minutes.
- **Cost:** nothing. Free plans only; no card needed.

## Before you start

- Open your "AI notes" document and add a heading: `Prompt versions`.
- The company in this lab, Northwind Leaf, is made up. All the product facts you need are below.
- Start a **new chat** for each version, so one answer does not influence the next.

## 1. Send the weak prompt

1. Open your assistant and start a new chat.
2. Send exactly this:

```text
write a post about our product
```

3. Copy the answer into your notes under `Version 1: weak prompt`.

What you should see: either a question back ("What is your product?") or a generic post full of guesses, such as a product name, features or a discount you never gave it. Write down one thing it had to guess.

## 2. Rewrite it with the four parts

Here are the facts about the product. In a real job they would come from your product team.

```text
Product: Cold Brew Green, green tea bags made to brew in cold water.
How to use: put 1 bag in 500 ml of cold water and leave it in the fridge for 6 to 8 hours.
Pack: 20 bags.
Launch: next Monday, on the Northwind Leaf website.
Taste: light, fresh, not bitter.
```

1. Start a new chat.
2. Send this four-part prompt. Each part is labelled so you can see it:

```text
Role: You are the social media writer for Northwind Leaf, a small online tea company.

Task: Write one short social media post announcing our new product, Cold Brew Green.

Context: Our readers are busy office workers who buy tea online. Use only these facts:
- green tea bags made to brew in cold water
- 1 bag in 500 ml of cold water, in the fridge for 6 to 8 hours
- pack of 20 bags
- launches next Monday on the Northwind Leaf website
- taste: light, fresh, not bitter
Do not mention prices, discounts or health benefits.

Format: Under 60 words. Three short sentences, then one line with two hashtags.
No emojis.
```

3. Copy the answer into your notes under `Version 2: four parts`.
4. Check it against the prompt: under 60 words, three sentences plus a hashtag line, no prices or health claims, and no facts you didn't give. Note anything that still misses.

What you should see: a post that uses your facts and the shape you asked for. The tone may still be generic, for example "Exciting news" or "Introducing", because you described the tone only in words.

## 3. Add three examples of your tone (few-shot)

Examples show the tone better than a description. These are three made-up past posts from Northwind Leaf, written in the voice the company wants: calm, practical and a little warm.

1. Start a new chat.
2. Send the four-part prompt from the previous part again, and add this block at the end, before you send it:

```text
Here are three past posts in our voice. Match their tone and length, not their topic.

Example 1:
Rainy evening? Our Assam Gold brews strong in three minutes and takes milk well. Keep a tin by the kettle.
#NorthwindLeaf #TeaTime

Example 2:
Our oolong sampler is back. Five small tins, five different leaves, one quiet weekend of tasting.
#NorthwindLeaf #Oolong

Example 3:
A small change: our tea bags are now plastic-free. Same tea, same taste, less to throw away.
#NorthwindLeaf #PlasticFree

Now write the post for Cold Brew Green.
```

3. Copy the answer into your notes under `Version 3: four parts and examples`.

What you should see: a shorter, calmer post that sounds like the examples, often starting with a small everyday situation. Example 3 is the slightly different case (an announcement of a change, not a product), which helps the model see that tone matters more than topic. If the new post copies the examples too closely, for example by reusing "Keep a tin by the kettle", note it: that is the model copying surface details.

## 4. Compare and save a template

1. In your notes, add one line per version: what was good and what was wrong.
2. Choose the best version (usually version 3) and save it as a template with the blanks marked in square brackets:

```text
Role: You are the social media writer for [company], [one line about the company].

Task: Write one short social media post announcing [product or news].

Context: Our readers are [audience]. Use only these facts:
- [fact 1]
- [fact 2]
- [fact 3]
Do not mention [things to avoid].

Format: Under [number] words. [Shape, for example three short sentences, then one line
with two hashtags.] No emojis.

Here are three past posts in our voice. Match their tone and length, not their topic.
Example 1: [post]
Example 2: [post]
Example 3: [post, ideally a slightly different case]

Now write the post for [product or news].
```

## Check your work

- Your notes hold three versions of the prompt (weak, four parts, four parts with examples), each with its answer and one line on what was good and what was wrong.
- Your notes hold a reusable template with the blanks marked that you would use again.

## Clean up

Nothing to clean up. Keep your notes document: later labs add to it.
