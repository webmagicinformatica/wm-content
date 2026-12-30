# Lab: Check a model for bias with a subgroup analysis

**Goal:** Audit a loan-approval model's decisions the way SageMaker Clarify and a human reviewer would. The model looks good overall, but you break its results down by group and find that it treats one group much worse. You'll measure accuracy, approval rate, recall and the false positive rate per group, compute **disparate impact**, and decide what to do about it.

**Where and cost:** Your own AWS account, in AWS CloudShell in the console, in US East (N. Virginia) `us-east-1`. The lab takes about 15 minutes. CloudShell is free, and the scripts call no AWS service, so the lab costs nothing.

## Before you start

- Sign in as your admin user, not the root user.
- Open **CloudShell** from the console's top bar.
- The data is made up: 250 past loan applications, each with the applicant's group (`A` or `B`, standing in for a protected attribute such as age band or gender), whether the person actually **repaid** a loan (`1` or `0`), and whether the model **approved** them (`1` or `0`).

## Step 1: Create the data

Copy this block into CloudShell and press Enter:

```bash
cat > make_data.py <<'EOF'
import csv, random
random.seed(1)
rows = []
def add(group, actual, predicted, n):
    rows.extend({"group": group, "repaid": actual, "approved": predicted} for _ in range(n))
add("A", 1, 1, 90); add("A", 1, 0, 10); add("A", 0, 0, 85); add("A", 0, 1, 15)
add("B", 1, 1, 15); add("B", 1, 0, 10); add("B", 0, 0, 23); add("B", 0, 1, 2)
random.shuffle(rows)
with open("loans.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["applicant", "group", "repaid", "approved"])
    w.writeheader()
    for i, r in enumerate(rows, 1):
        w.writerow({"applicant": i, **r})
print(len(rows), "rows written to loans.csv")
EOF
python3 make_data.py
head -5 loans.csv
```

You see `250 rows written to loans.csv` and the header plus the first rows, each in the form `applicant,group,repaid,approved`. Group A has 200 rows and group B only 50: the data is **imbalanced**, a common source of bias on its own.

## Step 2: Look at the overall numbers first

Create the audit script and run it:

```bash
cat > audit.py <<'EOF'
import csv

rows = list(csv.DictReader(open("loans.csv")))


def report(name, rs):
    tp = sum(1 for r in rs if r["repaid"] == "1" and r["approved"] == "1")
    fn = sum(1 for r in rs if r["repaid"] == "1" and r["approved"] == "0")
    tn = sum(1 for r in rs if r["repaid"] == "0" and r["approved"] == "0")
    fp = sum(1 for r in rs if r["repaid"] == "0" and r["approved"] == "1")
    n = len(rs)
    approval_rate = (tp + fp) / n
    print(f"{name:<8}{n:>6}{(tp + tn) / n:>10.1%}{approval_rate:>10.1%}{tp / (tp + fn):>9.1%}{fp / (fp + tn):>9.1%}")
    return approval_rate


print(f"{'':<8}{'rows':>6}{'accuracy':>10}{'approved':>10}{'recall':>9}{'FPR':>9}")
report("overall", rows)
rate_a = report("group A", [r for r in rows if r["group"] == "A"])
rate_b = report("group B", [r for r in rows if r["group"] == "B"])
print(f"\nDisparate impact (approval rate B / A): {rate_b / rate_a:.2f}")
EOF
python3 audit.py
```

You see:

```text
          rows  accuracy  approved   recall      FPR
overall    250     85.2%     48.8%    84.0%    13.6%
group A    200     87.5%     52.5%    90.0%    15.0%
group B     50     76.0%     34.0%    60.0%     8.0%

Disparate impact (approval rate B / A): 0.65
```

Read only the **overall** line first: 85% accuracy and 84% recall. Many teams would ship this model.

## Step 3: Read the subgroup lines

Now compare group A with group B:

1. **Accuracy**: 87.5% against 76%. The model makes more mistakes on group B.
2. **Approved** (the approval rate): 52.5% of group A get a loan, but only 34% of group B.
3. **Recall** (of the people who would repay, how many were approved): 90% for A, only **60%** for B. Four in ten creditworthy B applicants are wrongly refused. Equal recall across groups is called **equal opportunity**.
4. **FPR** (false positive rate: of those who would not repay, how many were approved): 15% for A, 8% for B. The model gives group A the benefit of the doubt, and not group B.
5. **Disparate impact** 0.65: group B is approved at 65% of group A's rate. A common rule of thumb, the **four-fifths rule**, flags anything below 0.80.

The overall numbers hid all of this because group B is only 20% of the data.

## Step 4: Decide what to do

Write down, in two or three sentences, what you would recommend. Good answers include:

- **Data**: collect more, and more representative, data for group B; check the labels for historical bias (past human decisions the model learned from).
- **Training**: rebalance or reweight the groups, and check which features act as proxies for the group (for example a postcode).
- **Process**: send borderline group B cases to **human review** (Amazon Augmented AI, A2I, can route low-confidence predictions to people), and monitor these per-group metrics in production.
- **Transparency**: record the analysis and its limits in the model's documentation (a model card).

On AWS, **SageMaker Clarify** calculates these measures for you, before training on the data (for example **class imbalance**, CI) and after training on the predictions (for example **disparate impact**, DI, and the **difference in positive proportions in predicted labels**, DPPL). It also explains which features drive each prediction. **SageMaker Model Monitor** can repeat the check on live traffic. Since 30 July 2026, Clarify, Model Monitor and Amazon A2I are closed to new customers (existing customers can keep using them), but the exam may still ask about them.

## Check your work

- You produced the table and the disparate impact of 0.65.
- You can explain why the overall 85% accuracy was misleading, and name at least two fixes.

## Clean up

```bash
rm -f make_data.py audit.py loans.csv
```

Nothing was created in your AWS account.

## Troubleshooting

- **`No such file or directory: 'loans.csv'`**: run Step 1 again; `audit.py` reads the file from the current folder.
- **The script prints nothing**: check you copied the whole block, including the last `EOF` line; `cat audit.py` shows what was saved.
- **Different numbers**: the data is generated from fixed counts, so the table should match exactly; if it doesn't, run Step 1 again to overwrite `loans.csv`.
