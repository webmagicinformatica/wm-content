# Lab: See underfitting and overfitting with a tiny model in CloudShell

**Goal:** Train three models of growing complexity on the same small, noisy data set, and compare their error on the training data with their error on data they have never seen. You will see underfitting (high bias), a good fit, and overfitting (high variance) as numbers, not just as words.

**Where and cost:** Your own AWS account, in AWS CloudShell in the console, in US East (N. Virginia) `us-east-1`. The lab takes about 10 minutes. CloudShell is free, and the script runs inside it without calling any AWS AI service, so the lab costs nothing.

## Before you start

- Sign in as your admin user, not the root user.
- Check that the Region selector in the console's top bar shows **US East (N. Virginia)**.
- Open **CloudShell**: choose the terminal icon in the console's top bar, or search for `CloudShell`. Wait until you see a prompt ending in `$`.

## Step 1: Install NumPy

NumPy is a Python library for numbers. In CloudShell, run:

```bash
pip3 install --user --quiet numpy
python3 -c "import numpy; print('numpy', numpy.__version__)"
```

You see `numpy` and a version number, such as `numpy 2.3.1`.

## Step 2: Create the experiment

Copy this whole block into CloudShell and press Enter. It writes a file called `fit.py`:

```bash
cat > fit.py <<'EOF'
import numpy as np

rng = np.random.default_rng(7)
x = np.sort(rng.uniform(0, 1, 24))
y = np.sin(2 * np.pi * x) + rng.normal(0, 0.25, x.size)  # the true pattern plus noise
train = np.arange(x.size) % 2 == 0                        # 12 points to learn from
test = ~train                                             # 12 points the model never sees

def mse(p, xs, ys):
    return float(np.mean((np.polyval(p, xs) - ys) ** 2))

print("degree  train_error  test_error")
for degree in (1, 3, 11):
    p = np.polyfit(x[train], y[train], degree)
    print(f"{degree:>6}  {mse(p, x[train], y[train]):>11.3f}  {mse(p, x[test], y[test]):>10.3f}")
EOF
```

What the script does:

- It makes 24 points that follow a wave (a sine curve) with random noise added, like real measurements.
- It keeps half of them as **training data** and hides the other half as **test data**.
- It fits three models, each a curve with a different number of bends: **degree 1** (a straight line), **degree 3** (a gentle curve) and **degree 11** (a curve with enough freedom to pass through all 12 training points).
- For each model it prints the **mean squared error**: the average of the squared distances between the model's predictions and the real values. Lower is better.

## Step 3: Run it and read the results

```bash
python3 -W ignore fit.py
```

You see a table like this (the last number can differ on your machine, but it will be very large):

```text
degree  train_error  test_error
     1        0.291       0.228
     3        0.069       0.032
    11        0.000      98.730
```

Read each row:

1. **Degree 1, underfitting.** The error is high on **both** training and test data. A straight line is too simple to follow a wave: the model has **high bias**. Adding more data won't help; the model needs more capacity or better features.
2. **Degree 3, a good fit.** The error is low on both sets, and the test error is about as low as the training error. The model learned the pattern, not the noise. This is the one you would deploy.
3. **Degree 11, overfitting.** The training error is `0.000`: the model memorised every training point, noise included. But on new data the error explodes. The model has **high variance**: it changes wildly with small changes in the data. A perfect training score is a warning sign, not a success.

The `-W ignore` option hides a warning NumPy prints for degree 11, which is itself a hint that the model is too complex for 12 points.

## Step 4: Try one change

Edit one number and run the script again, to see what moves the result:

- Change `(1, 3, 11)` to `(1, 3, 5, 7, 9, 11)`: the training error keeps falling as the degree grows, but the test error is lowest at degree 3 and then climbs, slowly at first and then steeply.
- Or change `24` (the number of points) to `200`, which gives 100 training points: degree 11 now scores about as well as degree 3 on the test data. More training data is one of the cures for overfitting.

You can edit the file with `nano fit.py` (save with Ctrl+O, Enter, exit with Ctrl+X), or run the `cat` block again with your change.

How this maps to the exam:

| Problem | Signs | Common fixes |
|---|---|---|
| Underfitting (high bias) | high training error and high test error | a more complex model, better features, train longer |
| Overfitting (high variance) | low training error, much higher test error | more data, a simpler model, regularisation, early stopping, data augmentation |

## Check your work

- Your table shows degree 1 with high error on both sets, degree 3 with low error on both, and degree 11 with almost zero training error and a huge test error.
- You can say which row is underfitting, which is overfitting, and which model you would deploy.

## Clean up

```bash
rm -f fit.py
pip3 uninstall -y numpy
```

Nothing was created in your AWS account. CloudShell keeps files in your home folder between sessions, so removing them keeps it tidy.

## Troubleshooting

- **`pip3: command not found`**: use `python3 -m pip install --user --quiet numpy` instead.
- **`ModuleNotFoundError: No module named 'numpy'`**: the install didn't finish; run the Step 1 commands again and look for an error message.
- **The degree 11 test error is a different large number**: that's expected; the exact value depends on tiny rounding differences. What matters is that it's far larger than the training error.
- **The script prints nothing**: check you copied the whole block in Step 2, including the last `EOF` line, then run `cat fit.py` to see the file.
