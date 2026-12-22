# How machines learn: supervised, unsupervised and reinforcement learning

Three requests land on your desk. Flag spam emails. Find groups among your customers. Teach a warehouse robot to move boxes without bumping into shelves. All three are machine learning problems, but each one needs a different way for the machine to learn.

## What it is and why it matters

Machine learning (ML) means a system learns patterns from data instead of following rules that a person wrote by hand. A model can learn in three main ways. What separates them is the kind of feedback the model gets while it learns:

- **Supervised learning**: every example comes with the right answer.
- **Unsupervised learning**: there are no answers, only data.
- **Reinforcement learning**: the model tries actions and gets rewards or penalties.

Picking the type is one of the first decisions in an ML project, because it decides what data you need. Exam questions often describe a short business scenario and ask which type fits.

## Supervised learning: learning with an answer key

In supervised learning, each training example has a **label**. A label is the correct answer that a person has attached to the example. Examples include photos labeled 'cat' or 'dog', emails marked spam or not spam, and past house sales with their final price.

The model learns the link between the input and this known **target**. It then predicts the target for new data it has never seen.

- Predict a **category**: is this email spam or not?
- Predict a **number**: what will this house sell for?

The target is known in advance. The catch is cost. Someone has to add the right answer to every example, and labels take time and money to create.

## Unsupervised learning: finding structure

In unsupervised learning, the data has **no labels**. There is no answer key, so the model looks for structure on its own.

- **Customer segments**: the model groups shoppers who behave in similar ways, without being told what the groups should be.
- **Anomaly detection**: the model learns what normal looks like, then flags the unusual transaction that does not fit.

The model finds the groups, but a person still decides what each group means, for example 'budget buyers' or 'weekend shoppers'.

## Reinforcement learning: learning by reward

Reinforcement learning (RL) works by trial and error:

1. An **agent**, which is the learner, takes an **action** in an **environment**. For example, a robot moves on a warehouse floor.
2. The environment returns a **reward** when the action helps, or a **penalty** when it hurts, such as bumping into a shelf.
3. Over many tries, the agent learns a strategy that collects the most reward over time.

Nobody shows the agent the right move in advance. RL suits robot control and game play. AWS once taught RL with AWS DeepRacer, a small self-driving model race car with a simulator, where learners wrote a reward function that scored how well the car drove. The DeepRacer console service has since been retired, but the reward-function idea is the part to remember.

The word 'agent' here means the learner in RL. It is not the same thing as an agentic AI assistant, even though the word is shared.

## Two more you should recognise

- **Semi-supervised learning** mixes a small labeled set with a much larger unlabeled one. This saves labeling cost.
- **Self-supervised learning** makes its own labels from raw data. For example, the model hides the next word in a sentence and tries to predict it.

Foundation models, the large models behind generative AI, are pre-trained largely self-supervised on huge amounts of text. That is why no person had to label all that text by hand.

| Type | Data | Feedback | Typical use |
|---|---|---|---|
| Supervised | Labeled | The right answer for each example | Spam filter, house price |
| Unsupervised | Unlabeled | None | Customer segments, anomalies |
| Reinforcement | Actions in an environment | Reward or penalty | Robot control, game play |
| Self-supervised | Raw, unlabeled | Labels made from the data itself | Pre-training foundation models |

## Worked example: one shop, three problems

An online shop has three ML ideas. Look for the clue word in each one.

| Problem | Clue | Type |
|---|---|---|
| Predict which orders will be returned, using past orders marked returned or kept | labeled historical data | Supervised |
| Group similar customers for marketing, with no labels | group similar | Unsupervised |
| Teach a warehouse robot the fastest route, earning a reward for each good move | reward | Reinforcement |

Clue words to look for in a question:

- 'labeled historical data', 'known outcome', predict a category or a number: **supervised**
- 'group similar', 'segments', 'find patterns' with no labels: **unsupervised**
- 'reward', 'penalty', 'trial and error': **reinforcement**

These words usually decide the answer before you read the options.

## Try it

This is a paper exercise. Nothing is created.

1. Read these four scenarios:
   - A hospital has scans, each marked by a doctor as healthy or not, and wants to flag new scans.
   - A streaming service wants to find groups of viewers with similar habits. Nobody has labeled the viewers.
   - A game studio wants a character to learn to finish a level by scoring points for progress.
   - A factory wants to spot unusual sensor readings, with no examples marked as faulty.
2. For each scenario, write the learning type and the clue word that decided it.
3. Check your answers: supervised (marked by a doctor), unsupervised (groups, no labels), reinforcement (points for progress), unsupervised (unusual readings, no labels).

## Exam tips

- Find the clue word before you read the options: labels point to supervised, 'group similar' to unsupervised, 'reward' to reinforcement.
- A bank with past transactions marked fraud or not fraud is a supervised problem. Spotting unusual transactions with no labels is unsupervised anomaly detection.
- Foundation models are pre-trained largely self-supervised. Nobody labels their training text by hand.
- An agent in reinforcement learning is the learner. Don't confuse it with an agentic AI assistant.
- The exam expects you to choose the right type, not to build or tune a model.

## Key terms

- **Label**: the correct answer attached to a training example.
- **Target**: the value a supervised model learns to predict, a category or a number.
- **Supervised learning**: learning from labeled examples.
- **Unsupervised learning**: finding structure, such as groups or anomalies, in unlabeled data.
- **Reinforcement learning**: an agent learns by reward and penalty in an environment.
- **Agent**: the learner in reinforcement learning.
- **Semi-supervised learning**: a few labeled examples plus many unlabeled ones.
- **Self-supervised learning**: the model makes its own labels from raw data.
