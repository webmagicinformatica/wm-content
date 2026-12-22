# The ML pipeline: from business goal and data to deployment and monitoring

A sales director asks your team for a model that predicts which customers will cancel next month. It is tempting to open a dataset and start training. But a useful model comes out of a sequence of stages, and the first stage has nothing to do with algorithms. That sequence is the **machine learning (ML) pipeline**, also called the ML lifecycle.

## What the ML pipeline is and why it matters

The ML pipeline is the set of stages that takes you from a business question to a model that runs in production and keeps working. Knowing the stages helps you in three ways:

- You can tell where a project is and what should happen next.
- You can see which team owns each piece of work.
- When something goes wrong, you know which stage to look at.

The pipeline is a **loop**, not a straight line. A model in production is watched, and when the world changes, the work goes back to the data.

## The stages, one by one

### Business goal and problem framing

Every pipeline starts with a **business goal**, such as reducing the number of customers who cancel each month. You then **frame** it as an ML problem: what exactly will the model predict, and is that a category (cancel or stay, a classification problem) or a number (a regression problem)?

Before anyone trains anything, agree on a **success measure**, both in business terms and in model terms. Also check that ML is the right tool. If a fixed rule already gives the exact answer you need, you don't need a model.

### Data collection

Data engineers **collect** the data from where it lives: databases, application logs, files. For supervised learning you also need **labels**, the known answers the model learns from.

### Exploratory data analysis (EDA)

You look at the data before you trust it. EDA means checking for missing values, odd outliers, and **class imbalance** (one outcome much rarer than another).

### Data preparation

You clean the data: remove duplicates, handle missing values and fix inconsistent formats. Then you **split** it into training, validation and test sets, so the model can later be judged on data it has never seen.

### Feature engineering

A **feature** is an input the model learns from. Feature engineering turns raw columns into useful inputs. A raw last-login date becomes 'days since last login', which says much more about a customer.

### Training, tuning and evaluation

- **Training**: an algorithm learns patterns from the training data. What it learns is the model.
- **Hyperparameter tuning**: hyperparameters are settings you choose before training, such as how deep a decision tree may grow. Tuning tries different settings and compares them on the validation data.
- **Evaluation**: the best model is tested on the test set. If it doesn't meet the agreed success measure, you go back for more data, better features or a different approach.

### Deployment and inference

**Deployment** puts the approved model into production, behind an endpoint for real-time requests or in a batch job. Using the model to get predictions is **inference**.

### Monitoring and retraining

The real world changes. Customers behave differently, prices change, and the live input data **drifts** away from the data the model learned from. Monitoring watches the inputs and, when real outcomes arrive, compares predictions with what actually happened. When it spots drift or falling quality, you **retrain** on fresh data. That arrow from monitoring back to data is what makes the pipeline a loop.

| Stage | What happens | Who usually leads |
|---|---|---|
| Business goal and framing | Goal, prediction target, success measure, is ML a fit | Business owner with data scientists |
| Data collection | Gather data and labels | Data engineers |
| EDA and preparation | Explore, clean, split | Data scientists |
| Feature engineering | Build useful inputs | Data scientists |
| Training, tuning, evaluation | Learn, try settings, test on unseen data | Data scientists |
| Deployment and inference | Run the model in production | ML engineers |
| Monitoring and retraining | Detect drift, retrain on fresh data | ML engineers |

## Worked example: predicting churn

The sales director's request, followed through the loop. The numbers are illustrative.

1. **Goal**: fewer cancellations. Framed as binary classification: will this customer cancel next month, yes or no?
2. **Data**: twelve months of account history, each account labeled churned or not.
3. **EDA**: churners are rare, so the classes are imbalanced.
4. **Features**: one engineered feature, days since last login, turns out to be a strong signal.
5. **Model**: the team trains a classifier, tunes it and checks it on the test set.
6. **Deployment**: the business only needs a list once a week, so the model runs as a weekly batch job, and the retention team calls the customers at highest risk.
7. **Monitoring**: months later, a new pricing plan changes how customers behave. The drift check flags it, and the team retrains with recent data.

## Who does what

- **Business owner**: sets the goal and success measure, and decides whether the result is good enough to use.
- **Data engineers**: build the flows that collect, store and move data, so it arrives clean and on time.
- **Data scientists**: explore the data, engineer features, train and evaluate models.
- **ML engineers**: take the model to production, deploy it, automate the steps and set up the monitoring that triggers retraining.

In a small team, one person may do several of these jobs. On AWS, Amazon SageMaker AI offers a feature for each stage; that mapping is covered when we look at Amazon SageMaker AI.

## Try it

A paper exercise; you need no AWS account for this.

1. Pick a business problem, for example: flag which support tickets are urgent.
2. Write the goal and one success measure in business terms.
3. Frame it: what does the model predict, and is it a category or a number?
4. List the data you would collect and what the label is.
5. Name two features you could engineer from raw fields.
6. Decide how it runs: real-time requests or a batch job.
7. Name one change in the real world that could cause drift, and who would notice it.
8. Clean up: nothing was created, so there is nothing to clean up.

## Exam tips

- Know the order: business goal and framing, data collection, EDA and preparation, feature engineering, training, tuning, evaluation, deployment, monitoring, retraining.
- Feature engineering happens before training, as part of data work. The exam expects you to recognise it, not to do it.
- Hyperparameters are chosen before training; tuning compares settings on validation data, and the final check uses unseen test data.
- 'Accuracy dropped months after launch' points to drift, caught by monitoring and fixed by retraining.
- Clue words: 'missing values' or 'duplicates' point to data preparation; 'distributions' or 'imbalance' point to exploratory data analysis.

## Key terms

- **ML pipeline (lifecycle)**: the stages from business goal to a monitored model in production.
- **Label**: the known answer for a training example.
- **Exploratory data analysis (EDA)**: inspecting data for gaps, outliers and imbalance.
- **Feature**: an input the model learns from.
- **Hyperparameter**: a setting chosen before training.
- **Inference**: using a trained model to get predictions.
- **Data drift**: live data moving away from the data the model was trained on.
- **Retraining**: training the model again on fresh data.
