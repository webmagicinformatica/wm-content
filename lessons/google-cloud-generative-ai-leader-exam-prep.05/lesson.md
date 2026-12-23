# How machines learn: supervised, unsupervised and reinforcement learning

A delivery company has three questions. Which parcels will arrive late tomorrow? Which of its depots behave alike? And how should a van choose its route as traffic changes through the day? All three can use machine learning, but each needs a different way of learning. Recognising which one fits a problem is a skill the exam tests, and a useful one in any project meeting.

Machine learning (ML) means a system learns patterns from data instead of following rules a person wrote by hand. There are three main approaches.

## Supervised learning

In **supervised learning**, the model learns from **labeled** examples. A label is the known answer attached to each example: "spam" or "not spam" on an email, the actual sales figure for a past month, "left" or "stayed" for a past customer.

The model studies many examples and their labels, then predicts the label for new examples it has not seen.

Typical business uses:

- Is this email spam or not? (a category, called classification)
- What will demand be next month? (a number, called regression)
- Will this customer cancel, or churn, in the next quarter?

The key ingredient is historical data with the right answers already recorded.

## Unsupervised learning

In **unsupervised learning**, the data has **no labels**. Nobody has said what the right answer is. The model looks for structure on its own: groups of similar items, or items that don't fit any group.

Typical business uses:

- **Customer segmentation**: grouping customers with similar buying habits, so marketing can treat each group differently.
- **Anomaly detection**: spotting unusual transactions that don't look like normal activity, so a person can review them.

The result needs human interpretation. The model can find five customer groups, but a person decides what each group means and what to do about it.

## Reinforcement learning

In **reinforcement learning**, an **agent** (the part that makes decisions) learns by trying actions in an environment and receiving **rewards** for good outcomes and **penalties** for bad ones. Over many attempts, it learns which actions lead to the most reward. It is learning by trial and error.

Typical uses include route planning, robotics, game play and managing resources such as energy use in a building.

Reinforcement learning also matters for gen AI. **Reinforcement learning from human feedback** (RLHF) uses people's ratings of model answers as the reward. It helps make an LLM's answers more helpful and safer.

## How foundation models use all three ideas

Foundation models are built in stages:

1. **Pre-training**, largely **self-supervised**, on huge amounts of unlabeled data. The data supplies its own labels: hide the next word of a sentence, and the real next word is the answer. No person has to label anything.
2. **Fine-tuning** with labeled examples of good instructions and responses.
3. **Feedback**, such as RLHF, to make answers more helpful and safe.

So the labeled, unlabeled and reward ideas all appear in the models you use every day.

## Comparing the three

| | Supervised | Unsupervised | Reinforcement |
|---|---|---|---|
| Data | Labeled examples | Unlabeled data | Rewards from actions |
| Goal | Predict a known answer | Find groups and patterns | Learn the best actions |
| Example | Will this customer churn? | Customer segments | Delivery route planning |

## A worked example

Back to the delivery company:

- **Late parcels**: it has two years of deliveries, each marked on time or late. That is labeled history, so this is **supervised** learning.
- **Similar depots**: there is no right answer to learn from; it wants groups. That is **unsupervised** learning.
- **Routing in changing traffic**: the system tries routes and is rewarded for faster, cheaper deliveries. That is **reinforcement** learning.

The question to ask each time: do we have the right answers recorded, do we want groups, or do we want a system that learns from outcomes?

## Try it

1. Open the Gemini app with your personal Google account.
2. Ask: "Here are three made-up business problems: predicting which invoices will be paid late from past invoices marked paid on time or late; grouping shoppers by browsing behaviour; teaching a warehouse robot to pick items faster through trial and reward. Which ML approach fits each, and why?"
3. Compare its answer with the clue words below.
4. Clean up: delete the chat from your Gemini activity if you don't want to keep it.

## Exam tips

- "Historical labeled data" or "predict a known outcome" points to **supervised** learning.
- "Group similar", "segments" or "find patterns" with no labels points to **unsupervised** learning.
- "Reward", "penalty" or "trial and error" points to **reinforcement** learning.
- Labeled history with a prediction as the goal is still supervised, even if the question also says "pattern".
- Foundation models are pre-trained largely **self-supervised** on unlabeled data, then fine-tuned with labeled examples and feedback.

## Key terms

- **Label**: the known answer attached to a training example.
- **Supervised learning**: learning from labeled examples to predict answers.
- **Unsupervised learning**: finding groups and patterns in unlabeled data.
- **Reinforcement learning**: learning which actions earn the most reward through trial and error.
- **RLHF**: reinforcement learning from human feedback, used to improve LLM answers.
