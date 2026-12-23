# Lab: Publish test and coverage reports from CodeBuild and enforce a coverage gate

**Goal:** Make AWS CodeBuild publish pytest results and a code coverage report to report groups, then add a quality gate that fails the build when line coverage drops below 80%.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 30 minutes. Three or four short builds use a few build minutes, usually inside the CodeBuild free tier; check the current pricing page.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**.
- Pick a suffix such as `ab-4821` for the bucket name.

## Step 1: Create the package and tests

Open **CloudShell** and run:

```bash
SFX=ab-4821
mkdir dop-tests && cd dop-tests
cat > calc.py <<'PY'
def add(a, b):
    return a + b


def grade(score):
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 50:
        return "C"
    return "F"
PY
cat > test_calc.py <<'PY'
from calc import add, grade


def test_add():
    assert add(2, 2) == 5   # deliberately wrong


def test_grade_a():
    assert grade(95) == "A"
PY
```

## Step 2: Write the buildspec

```bash
cat > buildspec.yml <<'YML'
version: 0.2
phases:
  install:
    commands:
      - pip install pytest pytest-cov
  build:
    commands:
      - pytest --junitxml=reports/junit.xml --cov=calc --cov-report=xml:reports/coverage.xml
reports:
  unit-tests:
    files:
      - junit.xml
    base-directory: reports
    file-format: JUNITXML
  coverage:
    files:
      - coverage.xml
    base-directory: reports
    file-format: COBERTURAXML
YML
```

Each entry under `reports` becomes a report group. CodeBuild creates them on the first run, named `dop-tests-unit-tests` and `dop-tests-coverage` (project name, a hyphen, then the key).

## Step 3: Upload the source and create the project

```bash
aws s3 mb s3://dop-tests-src-$SFX
zip -r ../dop-tests.zip . && aws s3 cp ../dop-tests.zip s3://dop-tests-src-$SFX/
```

1. Open **CodeBuild > Build projects > Create build project**.
2. Project name: `dop-tests`.
3. Source provider: **Amazon S3**, Bucket `dop-tests-src-<suffix>`, S3 object key `dop-tests.zip`.
4. Environment: **Managed image**, **Amazon Linux**, Runtime **Standard**, the latest image. Service role: **New service role**.
5. Buildspec: **Use a buildspec file**.
6. Logs: keep **CloudWatch logs** on, Group name `/aws/codebuild/dop-tests`.
7. Choose **Create build project**.

The new service role includes permission to create and update report groups for this project.

## Step 4: Run the first build

1. Choose **Start build**. The build fails in the **BUILD** phase because `test_add` fails.
2. Open the build run and choose the **Reports** tab. Open the unit test report: 2 tests, 1 failed, with the assertion message.
3. Open the coverage report. Line coverage is about 50%, because the tests never reach the `B`, `C` and `F` branches.

Reports are uploaded even when the build fails, which is exactly when you need them.

## Step 5: Fix the test and add the coverage gate

```bash
sed -i 's/add(2, 2) == 5   # deliberately wrong/add(2, 2) == 4/' test_calc.py
cat > buildspec.yml <<'YML'
version: 0.2
phases:
  install:
    commands:
      - pip install pytest pytest-cov
  build:
    commands:
      - pytest --junitxml=reports/junit.xml --cov=calc --cov-report=xml:reports/coverage.xml
  post_build:
    commands:
      - python3 -c "import sys, xml.etree.ElementTree as ET; r = float(ET.parse('reports/coverage.xml').getroot().get('line-rate')) * 100; print(f'Line coverage {r:.1f}%'); sys.exit(0 if r >= 80 else 1)"
reports:
  unit-tests:
    files:
      - junit.xml
    base-directory: reports
    file-format: JUNITXML
  coverage:
    files:
      - coverage.xml
    base-directory: reports
    file-format: COBERTURAXML
YML
```

The script reads the `line-rate` attribute from the Cobertura file and exits with 1 when it is below 0.80. A non-zero exit code in a phase command fails the build. pytest-cov can do the same with `--cov-fail-under=80`; the script shows the exit-code principle.

## Step 6: Fail the gate, then pass it

```bash
rm -f ../dop-tests.zip && zip -r ../dop-tests.zip . -x 'reports/*' && aws s3 cp ../dop-tests.zip s3://dop-tests-src-$SFX/
```

Choose **Start build**. Tests pass, but the build fails in **POST_BUILD** and the log shows `Line coverage 50.0%`.

Now add tests for the other branches:

```bash
cat >> test_calc.py <<'PY'


def test_grade_others():
    assert grade(80) == "B"
    assert grade(60) == "C"
    assert grade(10) == "F"
PY
rm -f ../dop-tests.zip && zip -r ../dop-tests.zip . -x 'reports/*' && aws s3 cp ../dop-tests.zip s3://dop-tests-src-$SFX/
```

Start the build again. It succeeds with `Line coverage 100.0%`.

## Check your work

- **CodeBuild > Report groups** lists `dop-tests-unit-tests` and `dop-tests-coverage`, each with a report per build.
- The test report of the first build shows the failed test, and the coverage reports show the rise from about 50% to 100%.
- Build history shows one build failed in POST_BUILD on the gate and the last one succeeded.

## Clean up

1. In **CodeBuild > Report groups**, select both groups and choose **Delete** (tick the option to delete their reports).
2. Delete the project: `aws codebuild delete-project --name dop-tests`.
3. Delete the bucket: `aws s3 rb s3://dop-tests-src-$SFX --force`.
4. Delete the log group: `aws logs delete-log-group --log-group-name /aws/codebuild/dop-tests`.
5. In **IAM > Roles**, delete `codebuild-dop-tests-service-role`, then delete its policy (`CodeBuildBasePolicy-dop-tests-us-east-1`) in **IAM > Policies**.
