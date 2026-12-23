"""The planned outline of AWS Certified DevOps Engineer - Professional (DOP-C02) Exam Prep (wm-lms CB25-03).

Planned in a Claude session from the official DOP-C02 exam guide (generator/inputs/exam-guides/<slug>.md, read
23 Dec 2026) and the current AWS documentation. The owner chose (22 Dec) to have the content written in Claude Code
sessions, not by the paid API. The course fills the existing empty Coming-soon shell of the same slug. Run once to write
courses/<slug>.yaml and the lesson and lab meta files (re-running keeps keys by title; written work is never
retitled):

    python3 generator/inputs/outlines/aws-devops-engineer-professional-exam-prep.py

New shared lessons are aws-devops.01 to .33 (registered in generator/inputs/aws-associate-shared.md, wm-content #49);
the rest reuses the aws-dev, aws-ops, aws-iam, aws-security, core and Security Specialty lessons as written.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "aws-devops-engineer-professional-exam-prep"
SCS = "aws-certified-security-specialty-exam-prep"

SHELL = "your own AWS account: the AWS console and AWS CloudShell in your browser, Region US East (N. Virginia) us-east-1"


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": exam}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, analogy=""):
    """A new shared library lesson: written course-neutral (no course or exam framing in the script) so the other AWS
    courses can reuse it; exam traps go in the reading text's "Exam tips"."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


def R(ref, title, exam=()):
    """A library lesson reused as written: its title, length and brief are the library's; only the exam tags are this
    course's. It keeps its one existing video (which names no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    if not meta.get("shared"):
        # another course's own lesson (Security Specialty), listed by its key: one lesson, many courses (P10-12)
        item.update(ref=None, key=ref, kind="course")
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=SHELL, ui="60%", env="console"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}



S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: the DOP-C02 exam and a lab account",
    "lessons": [
        L("The DOP-C02 exam: six domains, 75 questions, 180 minutes", 6,
          "Explain how the AWS Certified DevOps Engineer - Professional exam is delivered, scored and weighted, what it expects of a candidate, and how this course maps to it.",
          ["who the exam is for: DevOps engineers with two or more years of provisioning, operating and managing AWS environments, plus programming or scripting",
           "format: 75 questions (65 scored, 10 unscored and unmarked), 180 minutes, multiple choice and multiple response",
           "scaled score 100-1,000 with 750 to pass, compensatory scoring, no penalty for guessing",
           "the six domains and weights: SDLC Automation 22%, Configuration Management and IaC 17%, Resilient Cloud Solutions 15%, Monitoring and Logging 15%, Incident and Event Response 14%, Security and Compliance 17%",
           "professional-level questions: long scenarios with several workable answers, where the best one meets every constraint (least operational overhead, most cost-effective, minimal downtime)",
           "out of scope: advanced networking, deep security recommendations, database design and full-stack coding",
           "what has changed since the guide was written: AWS OpsWorks ended, Incident Manager closed to new customers, CodeGuru Security ended, ECS gained native blue/green and canary; the exam fee (US$300 at the time of writing) and details are on the official page"],
          "the six domains as blocks sized by weight, then a long scenario question with its constraint words highlighted.", ["D1", "D2", "D3", "D4", "D5", "D6"]),
        R("core-exam.02", "Reading an exam guide: domains, weights and objectives"),
        R(f"{SCS}.02", "A safe AWS account for security labs: root MFA, an admin user, a budget and CloudShell"),
        R("core-exam.03", "A 30-day study plan that works"),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Number of scored and unscored questions",
        "The passing scaled score",
        "Compensatory scoring",
        "The heaviest domain",
        "Multiple response questions",
        "What is out of scope",
        "Reading constraint words in a scenario",
        "Why OpsWorks answers are legacy",
        "Setting up a budget before labs",
        "Using the domain weights to plan study time",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "CI/CD pipelines on AWS",
    "lessons": [
        R("aws-dev.37", "AWS CodeBuild and AWS CodeArtifact: buildspec, phases, artifacts, caching and packages", exam=["D1"]),
        R("aws-dev.38", "AWS CodePipeline: sources, stages, actions, approvals and multi-environment releases", exam=["D1"]),
        N("aws-devops.01", "Pipeline sources and triggers: AWS CodeConnections, GitHub, GitLab, AWS CodeCommit and Amazon S3", 7,
          "Connect a pipeline to the right source repository, choose how changes start it, and design a branching model that maps branches to environments.",
          ["AWS CodeConnections (formerly CodeStar Connections): a connection resource that links GitHub, GitHub Enterprise Server, GitLab and Bitbucket to CodePipeline, CodeBuild and other services; it starts PENDING until the app is authorised",
           "AWS CodeCommit is generally available again; it still uses EventBridge to start pipelines, and an Amazon S3 source uses EventBridge with CloudTrail data events or polling",
           "how a source change reaches a pipeline: webhooks for connections, EventBridge rules for CodeCommit, ECR image pushes and S3 objects; why polling is the legacy option",
           "full clone vs the default zip artifact: when a build needs Git metadata (tags, history), use the full clone option and the connection permission codeconnections:UseConnection",
           "branching models: trunk-based with short-lived branches and feature flags vs GitFlow; one pipeline per main branch vs a pipeline per environment",
           "pull request builds with CodeBuild webhooks and filter groups (event type, base branch, file path) for checks before a merge",
           "Git tags and release branches for production releases; protecting main with required reviews and status checks in the Git provider"],
          "a Git provider on the left, a CodeConnections link in the middle, and three arrows into a pipeline: push to main, pull request to a CodeBuild check, tag to production.", ["D1"],
          analogy="A connection is a door key that the Git provider hands to AWS once; after that, every pipeline that needs the repository uses the same key."),
        N("aws-devops.02", "AWS CodePipeline V2 in depth: triggers, variables, execution modes and stage conditions", 8,
          "Configure a V2 pipeline with trigger filters, pipeline-level and action variables, the right execution mode and stage conditions that roll back automatically.",
          ["pipeline types V1 and V2: V2 adds triggers, pipeline-level variables, execution modes and stage conditions, and is billed per action-execution minute instead of per active pipeline",
           "triggers with filters: push and pull request events, branch, tag and file path include and exclude patterns, so one repository can drive several pipelines",
           "variables: namespaces on actions (#{SourceVariables.CommitId}), output variables from CodeBuild exported-variables, and pipeline-level variables set when a run starts",
           "execution modes: SUPERSEDED (default, newer run replaces a waiting one), QUEUED (runs wait in order) and PARALLEL (independent runs, for example per branch)",
           "stage conditions: entry conditions (gate on a CloudWatch alarm or a time window), on-success and on-failure conditions with rollback to the last successful execution or retry",
           "manual approvals with an SNS notification and a URL to review; approvals time out after seven days",
           "action types: source, build, test, deploy, approval and invoke (Lambda, Step Functions); the Commands action for short shell steps"],
          "a V2 pipeline diagram: a trigger filter on main and tags, stages Build, Test, Approve, Deploy, with an entry condition on an alarm and an on-failure rollback arrow.", ["D1"],
          analogy="Execution modes are queue rules at a ticket desk: serve only the latest customer, serve everyone in order, or open a desk per customer."),
        N("aws-devops.03", "Multi-account pipelines: cross-account roles, KMS-encrypted artifacts and deployment accounts", 8,
          "Build a pipeline in a tooling account that deploys safely into separate development, test and production accounts.",
          ["why a tooling (shared services) account: one place for pipelines, separate blast radius for each workload account",
           "the artifact bucket and the customer managed KMS key in the tooling account; the default AWS managed key can't be shared across accounts, so cross-account pipelines need a customer managed key",
           "the key policy and bucket policy that let target-account roles read artifacts",
           "a cross-account role in each target account trusted by the tooling account; CodePipeline actions with a roleArn; CloudFormation deploy actions with a separate CloudFormation execution role",
           "promotion between accounts: build once, deploy the same artifact to dev, test and prod with approvals between them",
           "deploying to many accounts and Regions at once: CloudFormation StackSets deploy actions and service-managed permissions with AWS Organizations",
           "common errors: AccessDenied on kms:Decrypt, a missing trust relationship, artifacts encrypted with the wrong key"],
          "a tooling account holding CodePipeline, an S3 artifact bucket and a KMS key, with arrows assuming roles into dev, test and prod accounts.", ["D1", "D6"],
          analogy="The tooling account is a courier service: it holds the locked parcels and a key copy for each recipient, and each building lets the courier in only through its own front door."),
        R("aws-dev.32", "Environment configuration: Parameter Store, Secrets Manager, AWS AppConfig and Lambda aliases", exam=["D1"]),
        R("core-cicd.06", "Secrets and cloud access from pipelines: OIDC instead of keys", exam=["D1", "D6"]),
    ],
    "labs": [
        LAB("Lab: Build a V2 pipeline with an S3 source, a CodeBuild stage and a manual approval", 4, 35,
            ["Create a versioned S3 bucket dop-src-<initials>-<digits> and upload app.zip containing a buildspec.yml that runs a test script and writes a build.txt artifact.",
             "Create a CodeBuild project dop-build using the managed Amazon Linux standard image, with source from CodePipeline.",
             "Create a V2 pipeline dop-pipeline: source Amazon S3 (app.zip, EventBridge change detection), build dop-build, then a manual approval stage with an SNS topic, then a stage that copies the artifact to a second bucket with the S3 deploy action.",
             "Set the execution mode to QUEUED, then upload two new versions of app.zip a few seconds apart and watch both runs queue.",
             "Export a variable from the buildspec (exported-variables: BUILD_ID) and reference #{BuildVariables.BUILD_ID} in the approval's comments field.",
             "Approve one run and reject the other; read each run's history and the variables it used."],
            "Two runs appear in QUEUED order, the approval shows the exported variable, and the approved run's artifact lands in the second bucket.",
            "Delete the pipeline, the CodeBuild project, the SNS topic and both buckets (empty them first, including versions). Cost: cents; V2 pipelines bill per action-execution minute after the free minutes."),
    ],
    "quiz": {"focus": [
        "What AWS CodeConnections does",
        "Starting a pipeline from CodeCommit or S3 changes",
        "Full clone vs the default source artifact",
        "V2 trigger filters",
        "SUPERSEDED vs QUEUED vs PARALLEL",
        "Stage conditions and automatic rollback",
        "Exporting variables from CodeBuild",
        "The KMS key for cross-account artifacts",
        "The CloudFormation execution role",
        "OIDC for an external CI system",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Automated testing in the pipeline",
    "lessons": [
        R("core-cicd.03", "Testing in the pipeline: unit, integration and quality gates", exam=["D1"]),
        N("aws-devops.04", "Automated tests in AWS pipelines: CodeBuild test reports, code coverage and pull request builds", 7,
          "Run unit and integration tests in AWS CodeBuild, publish test and coverage reports, fail the build on a quality gate, and run checks on every pull request.",
          ["where each test type runs: unit tests and linting on every commit and pull request, integration tests against a deployed test environment, acceptance and UI tests before production",
           "the buildspec reports section: test report groups (JUnit XML, Cucumber, TestNG, NUnit, Visual Studio TRX) and code coverage reports (JaCoCo, Cobertura, Clover, SimpleCov, LCOV)",
           "exit codes: any command that returns non-zero fails the phase and the build; on-failure ABORT or CONTINUE; finally blocks",
           "quality gates: fail the build if coverage is below a threshold, using a script that reads the coverage report",
           "pull request builds: CodeBuild webhooks with filter groups, build status reported back to the Git provider, or a V2 pipeline triggered on pull requests",
           "integration tests that call AWS: a Lambda invoke action or a CodeBuild test action against the deployed stack's outputs, with a test role",
           "batch builds (build matrix and build graph) to run test suites in parallel"],
          "a buildspec with a reports block, then a CodeBuild report page with passed and failed tests and a coverage percentage, then a red X on a pull request.", ["D1"]),
        N("aws-devops.05", "Testing at scale: load tests, performance benchmarks, CloudWatch Synthetics canaries and exit codes", 7,
          "Add load and performance tests to a pipeline, monitor a live application with synthetic canaries, and use health and exit codes to decide whether a release is good.",
          ["load and stress tests: Distributed Load Testing on AWS (an AWS Solution running containers on AWS Fargate), or tools such as k6, JMeter and Locust in CodeBuild",
           "performance benchmarks as a gate: compare latency percentiles (p95, p99) and error rate to a baseline, fail the stage on regression",
           "testing at scale needs a production-like environment and quotas raised in advance",
           "Amazon CloudWatch Synthetics canaries: scripted checks (heartbeat, API, broken link, visual and UI workflow) on a schedule, with screenshots, HAR files and CloudWatch metrics",
           "canaries in a pipeline: run a canary after deploy and alarm on SuccessPercent; the same alarm can gate CodeDeploy rollback",
           "application health from exit codes: test runners, health-check scripts in CodeDeploy ValidateService hooks and container health checks all signal pass or fail by their exit status",
           "CloudWatch RUM for real-user monitoring in one sentence"],
          "a load test ramping virtual users while a p99 latency line crosses a red threshold, then a Synthetics canary turning red and an alarm stopping the pipeline.", ["D1", "D5"]),
        N("aws-devops.06", "Security scans in the pipeline: Amazon Inspector, SBOMs, secret scanning and quality gates", 7,
          "Scan code, dependencies and container images in a pipeline, produce a software bill of materials, and block a release that has critical findings.",
          ["what to scan and when: static analysis (SAST) and secret scanning on commit, dependency (SCA) and image scanning in the build, dynamic tests (DAST) against a test environment",
           "Amazon Inspector: continuous scanning of Amazon ECR images, EC2 instances, Lambda functions and code repositories (Inspector code security); Amazon CodeGuru Security ended on 20 Nov 2025",
           "the Inspector CI/CD integration: inspector-sbomgen creates a CycloneDX or SPDX SBOM and the Inspector Scan API returns vulnerabilities, so a CodeBuild step can fail on a severity threshold",
           "Amazon ECR scanning: basic scanning vs enhanced scanning with Amazon Inspector; scan on push and continuous rescans",
           "secret scanning: pre-commit hooks and Git provider secret scanning; never put credentials in buildspecs or environment variables in plain text",
           "infrastructure checks: cfn-lint, CloudFormation Guard and cdk-nag as gates",
           "acting on findings: Inspector findings in Security Hub and EventBridge, with suppression rules for accepted risk"],
          "a pipeline with four scanner badges (secrets, SAST, SBOM plus image scan, IaC) and a red gate that stops a build with a critical CVE.", ["D1", "D6"]),
    ],
    "labs": [
        LAB("Lab: Publish test and coverage reports from CodeBuild and enforce a coverage gate", 2, 30,
            ["In CloudShell, create a small Python package with two functions and pytest tests (one test deliberately failing), plus pytest-cov.",
             "Write a buildspec.yml that installs pytest and pytest-cov, runs pytest with --junitxml=reports/junit.xml and --cov-report=xml:reports/coverage.xml, and defines a reports section with a JUNITXML test report group and a COBERTURAXML coverage report group.",
             "Zip it, upload it to an S3 bucket and create a CodeBuild project dop-tests with that S3 source.",
             "Start a build and open the Reports tab: see the failed test and the coverage percentage.",
             "Fix the failing test and add a post_build command that fails the build when line coverage is under 80% (a short Python script reading coverage.xml).",
             "Run the build twice: once below the threshold (build fails on the gate) and once above it (build succeeds)."],
            "The CodeBuild report group shows test results and a coverage report, and the coverage gate fails one build and passes the next.",
            "Delete the CodeBuild project, its report groups, the S3 bucket and the CloudWatch log group /aws/codebuild/dop-tests. Cost: a few build minutes, usually inside the free tier."),
    ],
    "quiz": {"focus": [
        "Which tests run on pull requests vs before production",
        "Report group formats in CodeBuild",
        "How a non-zero exit code affects a build",
        "Enforcing a coverage threshold",
        "Running load tests at scale",
        "What a Synthetics canary measures",
        "Using a canary alarm to stop a deployment",
        "Generating an SBOM with Amazon Inspector",
        "ECR basic vs enhanced scanning",
        "Replacing CodeGuru Security",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Artifacts and machine images",
    "lessons": [
        R("aws-dev.31", "Container images for deployment: Dockerfiles, Amazon ECR, tags, scanning and lifecycle policies", exam=["D1"]),
        N("aws-devops.07", "Artifact repositories at scale: AWS CodeArtifact, Amazon S3 and Amazon ECR replication and pull through cache", 7,
          "Design artifact storage for many teams and accounts: package repositories with CodeArtifact, versioned artifacts in S3, and container images replicated and cached in Amazon ECR.",
          ["CodeArtifact domains and repositories: one domain per organization, repositories per team, upstream repositories and external connections to public registries (npmjs, PyPI, Maven Central)",
           "cross-account access with domain and repository resource policies; aws codeartifact login and the 12-hour default authorization token",
           "package version status and disposal, and package origin controls that block dependency-substitution attacks",
           "Amazon S3 as an artifact store: versioning, immutable build numbers in keys, lifecycle rules to expire old builds, and KMS encryption",
           "Amazon ECR at scale: cross-Region and cross-account replication rules, repository creation templates, pull through cache rules for Docker Hub, Quay and other registries",
           "immutable image tags, lifecycle policies to expire untagged images, and repository policies for cross-account pulls",
           "artifact lifecycle: promote the same artifact through environments; never rebuild for production"],
          "a CodeArtifact domain with team repositories and an upstream to PyPI, beside an ECR registry replicating images to a second Region and pulling Docker Hub images through a cache.", ["D1"],
          analogy="An upstream repository is a corner shop that orders from the wholesaler the first time you ask, then keeps the item on its own shelf."),
        N("aws-devops.08", "EC2 Image Builder: recipes, components, pipelines and distributing AMIs and container images", 7,
          "Automate the build, hardening, testing and distribution of AMIs and container images with EC2 Image Builder.",
          ["image recipes (parent image plus build and test components) and container recipes; components written in the AWSTOE YAML document format with build, validate and test phases",
           "infrastructure configuration (instance type, subnet, IAM instance profile, logging to S3) and distribution settings (Regions, accounts, launch permissions, launch templates to update)",
           "image pipelines on a schedule or when a dependency updates; semantic versioning of images",
           "built-in security: Amazon Inspector scanning of the output image, CIS and STIG hardening components",
           "sharing: distributing AMIs to other accounts and Regions, and AWS RAM for sharing components and recipes",
           "lifecycle policies to deprecate and delete old AMIs and snapshots",
           "golden images and immutable infrastructure: Auto Scaling launch templates point at the new AMI, then an instance refresh rolls it out"],
          "an Image Builder pipeline: parent AMI, build components, test components, Inspector scan, then distribution arrows to two Regions and a launch template update.", ["D1", "D2"],
          analogy="A golden image is a cake recipe baked once in a test kitchen, checked, then copied to every bakery so each shop serves the same cake."),
    ],
    "labs": [
        LAB("Lab: Use AWS CodeArtifact as a PyPI proxy and publish a package", 2, 25,
            ["Create a CodeArtifact domain dop-domain and a repository team-python with an upstream repository pypi-store that has an external connection to public:pypi.",
             "In CloudShell, run aws codeartifact login --tool pip --domain dop-domain --repository team-python and install the requests package; list package versions in pypi-store to see it was cached.",
             "Build a tiny Python package mylib 0.1.0 with a pyproject.toml, then log in with --tool twine and publish it to team-python.",
             "Install mylib from team-python in a new virtual environment.",
             "Set the package origin controls for mylib to block upstream (publish ALLOW, upstream BLOCK) and explain why this stops dependency substitution.",
             "Add a repository policy that would let another account read team-python (use 111122223333 as the example account) and validate it."],
            "requests is cached in pypi-store, mylib 0.1.0 is published and installed from team-python, and its origin controls block upstream versions.",
            "Delete the repositories and the domain (aws codeartifact delete-repository, then delete-domain). Cost: cents; CodeArtifact charges per GB stored and per request, with a free tier."),
    ],
    "quiz": {"focus": [
        "CodeArtifact domains vs repositories",
        "Upstream repositories and external connections",
        "Package origin controls",
        "Cross-account access to CodeArtifact",
        "ECR cross-Region replication",
        "ECR pull through cache",
        "Immutable tags and lifecycle policies",
        "Image Builder recipes and components",
        "Distributing AMIs to other accounts and Regions",
        "Rolling out a new golden AMI",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Deployment strategies for instances, containers and serverless",
    "lessons": [
        R("core-cicd.05", "Deployment strategies: rolling, blue/green, canary and feature flags", exam=["D1"]),
        R("aws-dev.39", "AWS CodeDeploy: AppSpec, lifecycle hooks, deployment configurations and rollback", exam=["D1"]),
        N("aws-devops.09", "Deploying containers safely: Amazon ECS rolling, blue/green, linear and canary deployments, and Amazon EKS", 8,
          "Choose and configure the right deployment strategy for Amazon ECS services and Amazon EKS workloads, with health checks and automatic rollback.",
          ["ECS rolling updates: minimumHealthyPercent and maximumPercent, the deployment circuit breaker with rollback, and CloudWatch alarms on the deployment",
           "ECS built-in blue/green (July 2025) and linear and canary (October 2025): two target groups or Service Connect, a bake time, lifecycle hooks that call Lambda for tests, and rollback without CodeDeploy",
           "CodeDeploy blue/green for ECS: still supported; ECS native strategies are now the recommended choice for new services",
           "task definition revisions and image tags: deploy by digest or immutable tag so a rollback really returns to the old image",
           "Amazon EKS: Kubernetes rolling updates (maxSurge, maxUnavailable), readiness probes, and progressive delivery with Argo Rollouts or Flagger; GitOps with Argo CD or Flux",
           "EKS cluster upgrades: control plane version, then managed node groups; EKS Auto Mode keeps nodes updated",
           "troubleshooting: tasks failing health checks, image pull errors, a circuit breaker stopping a bad deployment"],
          "an ECS service shifting 10% of traffic to a green task set, a bake timer, an alarm firing, and traffic returning to blue; then a Kubernetes rolling update replacing pods.", ["D1", "D3"]),
        N("aws-devops.10", "Immutable vs mutable deployments on EC2: instance refresh, Elastic Beanstalk policies and storage patterns", 7,
          "Pick a mutable or immutable deployment for EC2 workloads, run it with Auto Scaling instance refresh, CodeDeploy or Elastic Beanstalk, and keep state out of the instances.",
          ["mutable (in-place) updates change running servers; immutable deployments replace them with new ones built from a new AMI or launch template version",
           "Auto Scaling instance refresh: minimum healthy percentage, warm-up, checkpoints, skip matching, and automatic rollback when alarms fire",
           "CodeDeploy in-place vs blue/green on EC2 Auto Scaling groups (copying the group and shifting the load balancer)",
           "Elastic Beanstalk deployment policies: all at once, rolling, rolling with an additional batch, immutable, traffic splitting; and blue/green by swapping environment CNAMEs",
           "application storage patterns: Amazon S3 for objects, Amazon EFS for shared files across instances and AZs, Amazon EBS for one instance's block storage (snapshots, Multi-Attach only for special cases)",
           "keeping instances stateless: sessions in DynamoDB or ElastiCache, logs shipped off the instance, configuration from Parameter Store",
           "choosing: speed and cost of mutable vs safety and easy rollback of immutable"],
          "two rows of servers: one being patched in place, one replaced by new servers from a new AMI behind the same load balancer; then Beanstalk policies as a comparison table.", ["D1", "D3"],
          analogy="Mutable is repainting a house while people live in it; immutable is building a new house next door and moving everyone in once it passes inspection."),
    ],
    "labs": [
        LAB("Lab: Shift Lambda traffic gradually with AWS SAM and CodeDeploy, and roll back on an alarm", 2, 35,
            ["In CloudShell, run sam init with the Python hello-world template (no container) into a folder dop-canary.",
             "In template.yaml add AutoPublishAlias: live and DeploymentPreference with Type Canary10Percent5Minutes and an Alarms list containing a new CloudWatch alarm on the function's Errors metric (Sum >= 1 over 1 minute).",
             "sam build and sam deploy --guided (stack dop-canary); invoke the function and note version 1 behind the live alias.",
             "Change the code so it raises an exception, deploy again, and watch the CodeDeploy deployment shift 10% of traffic to version 2.",
             "Invoke the alias in a loop until the alarm goes into ALARM; watch CodeDeploy stop and roll traffic back to version 1.",
             "Fix the code, deploy a third time and let the canary complete."],
            "The second deployment rolls back automatically when the alarm fires and the third reaches 100% on the new version.",
            "sam delete --stack-name dop-canary and delete the log groups. Cost: cents; Lambda and CodeDeploy for Lambda are inside the free tier for this lab."),
    ],
    "quiz": {"focus": [
        "Rolling vs blue/green vs canary vs linear",
        "CodeDeploy AppSpec hooks on EC2",
        "Lambda traffic shifting and alarms",
        "The ECS deployment circuit breaker",
        "ECS native blue/green vs CodeDeploy for ECS",
        "Rolling updates on Amazon EKS",
        "Auto Scaling instance refresh",
        "Elastic Beanstalk immutable vs rolling with additional batch",
        "EFS vs EBS vs S3 for application data",
        "Why immutable deployments roll back faster",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Infrastructure as code with CloudFormation, SAM and the CDK",
    "lessons": [
        R("aws-dev.36", "AWS CloudFormation for developers: templates, parameters, outputs, change sets and rollback", exam=["D2"]),
        R("aws-ops.16", "AWS CloudFormation for operators: change sets, drift, stack policies, rollback and errors", exam=["D2"]),
        N("aws-devops.11", "CloudFormation on instances: cfn-init, cfn-signal, creation policies, update policies and wait conditions", 7,
          "Configure EC2 instances and Auto Scaling groups from a CloudFormation template so the stack waits for software to be ready and updates fleets safely.",
          ["user data vs AWS::CloudFormation::Init metadata: packages, groups, users, sources, files, commands and services, in configSets",
           "the helper scripts: cfn-init reads the metadata, cfn-signal reports success or failure, cfn-hup watches for metadata changes and re-runs, cfn-get-metadata",
           "CreationPolicy with a ResourceSignal count and timeout, so a stack fails and rolls back if instances never become healthy",
           "WaitCondition and WaitConditionHandle for resources outside the stack, and why CreationPolicy is preferred for instances",
           "UpdatePolicy on Auto Scaling groups: AutoScalingRollingUpdate (MinInstancesInService, MaxBatchSize, PauseTime, WaitOnResourceSignals), AutoScalingReplacingUpdate and AutoScalingScheduledAction",
           "DeletionPolicy and UpdateReplacePolicy (Retain, Snapshot) to protect data",
           "troubleshooting: /var/log/cfn-init.log and cloud-init-output.log, a timeout with no signal, and disabling rollback to inspect a failed instance"],
          "a template excerpt with Metadata and CreationPolicy, then an instance running cfn-init, sending cfn-signal, and the stack turning CREATE_COMPLETE.", ["D2"]),
        N("aws-devops.12", "Extending CloudFormation: custom resources, macros, modules, nested stacks and Hooks", 8,
          "Extend and organise CloudFormation with custom resources, macros, modules, nested stacks and cross-stack references, and enforce rules before resources are created with Hooks.",
          ["custom resources backed by Lambda or SNS: the Create, Update and Delete request types, the response URL, and why a function that never responds blocks the stack for up to an hour",
           "the registry: public and private resource types, third-party types and AWS::CloudFormation modules (reusable template fragments)",
           "macros (AWS::Serverless is the transform behind SAM, AWS::Include) and writing your own macro with Lambda",
           "nested stacks vs cross-stack references with Export and Fn::ImportValue: reuse vs loose coupling, and why an export in use can't be removed",
           "dynamic references to Parameter Store and Secrets Manager ({{resolve:ssm:...}} and {{resolve:secretsmanager:...}})",
           "CloudFormation Hooks: proactive checks that fail or warn before a create, update or delete, including Guard and Lambda hooks managed in the console",
           "stack refactoring and resource import to move resources between stacks without replacing them"],
          "a parent stack with two nested stacks, a custom resource calling a Lambda function and replying to a pre-signed URL, and a Hook blocking an unencrypted bucket.", ["D2"]),
        R("aws-ops.17", "CloudFormation StackSets and AWS RAM: deploying and sharing across accounts and Regions", exam=["D2"]),
        R("aws-dev.33", "AWS SAM: templates, sam build, sam local, sam sync and sam deploy", exam=["D2"]),
        R("aws-dev.34", "AWS CDK for developers: constructs, synth, diff, deploy and testing infrastructure", exam=["D2"]),
    ],
    "labs": [
        LAB("Lab: Make a stack wait for a configured instance with cfn-init, cfn-signal and a creation policy", 3, 35,
            ["Write a CloudFormation template with one t3.micro (or t4g.micro) instance in the default VPC using the latest Amazon Linux 2023 AMI from the public SSM parameter.",
             "Add AWS::CloudFormation::Init metadata that installs httpd, writes /var/www/html/index.html and enables the service.",
             "In user data, run /opt/aws/bin/cfn-init and then /opt/aws/bin/cfn-signal with the exit code of cfn-init; add a CreationPolicy with Count 1 and Timeout PT10M.",
             "Create the stack and watch the instance send its signal before CREATE_COMPLETE; open the page through the instance's public DNS (security group allowing HTTP from your IP only).",
             "Break the metadata (a package name that doesn't exist), create a second stack and watch it fail and roll back when cfn-signal reports failure.",
             "Read /var/log/cfn-init.log on the first instance with Session Manager or EC2 Instance Connect."],
            "The first stack reaches CREATE_COMPLETE only after the signal and serves the page; the broken stack rolls back with a failed signal.",
            "Delete both stacks. Cost: under US$0.05 for an hour of a t3.micro, or free-tier eligible."),
    ],
    "quiz": {"focus": [
        "cfn-init vs user data",
        "cfn-signal and CreationPolicy",
        "AutoScalingRollingUpdate settings",
        "DeletionPolicy Retain and Snapshot",
        "Custom resource responses",
        "Nested stacks vs exports",
        "Dynamic references to secrets",
        "CloudFormation Hooks",
        "StackSets with service-managed permissions",
        "Drift detection",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Governed infrastructure and multi-account automation",
    "lessons": [
        N("aws-devops.13", "Governed, reusable infrastructure: AWS Service Catalog, CloudFormation Guard and AWS CDK Aspects", 7,
          "Package approved infrastructure patterns so teams can launch them safely, and enforce standards in templates before they are deployed.",
          ["AWS Service Catalog: portfolios, products (CloudFormation or Terraform), versions, constraints (launch, template, notification, tag update) and sharing portfolios across an organization",
           "launch constraints: users launch products with a launch role, without broad IAM permissions themselves",
           "AWS Service Catalog AppRegistry to group stacks into applications",
           "CloudFormation modules and private registry types as reusable building blocks",
           "the AWS CDK: L1, L2 and L3 constructs, publishing an internal construct library through CodeArtifact, and Aspects that check or change every construct (for example, enforce encryption); cdk-nag rule packs",
           "AWS CloudFormation Guard: policy-as-code rules run in a pipeline (cfn-guard validate) or as a Guard Hook",
           "change management for IaC: pull requests, change sets reviewed before execution, and stack policies on critical resources"],
          "a central platform team publishing a Service Catalog product and a CDK construct library, and a developer launching an approved stack while a Guard rule rejects a non-compliant one.", ["D2", "D6"],
          analogy="Service Catalog is a company canteen menu: staff choose from dishes the kitchen has already approved instead of cooking whatever they like."),
        R("aws-iam.06", "AWS Organizations: accounts, OUs and service control policies", exam=["D2", "D6"]),
        R(f"{SCS}.13", "AWS Control Tower: landing zone, controls and Account Factory", exam=["D2"]),
        N("aws-devops.15", "Automating account vending: Account Factory, AFT, Customizations for Control Tower and Organizations APIs", 7,
          "Automate the creation, baseline configuration and onboarding of new AWS accounts at scale.",
          ["why vend accounts: one account per workload and environment, with the same baseline every time",
           "Control Tower Account Factory in the console or through Service Catalog; enrolling existing accounts and registering OUs",
           "Account Factory for Terraform (AFT): account requests in a Git repository, a pipeline that creates the account and applies global and account-level customizations",
           "Customizations for AWS Control Tower (CfCT): a manifest of CloudFormation templates and SCPs applied by a pipeline on lifecycle events",
           "Control Tower lifecycle events in EventBridge (CreateManagedAccount) to trigger extra onboarding",
           "Organizations APIs directly: CreateAccount, the OrganizationAccountAccessRole, moving accounts between OUs, and StackSets with automatic deployment to new accounts",
           "baselines to apply: CloudTrail and Config (already set by the landing zone), IAM Identity Center permission sets, budgets, networking, security services through delegated administrators"],
          "a Git commit with an account request flowing through AFT: account created, moved to an OU, baseline stacks applied, Identity Center access assigned.", ["D2"]),
        R(f"{SCS}.14", "Delegated administrators: running security services centrally", exam=["D2", "D6"]),
    ],
    "labs": [
        LAB("Lab: Offer an approved S3 bucket through AWS Service Catalog with a launch constraint", 1, 30,
            ["Write a CloudFormation template for an S3 bucket with versioning, default encryption and Block Public Access, with a BucketSuffix parameter.",
             "Create a Service Catalog portfolio dop-portfolio and a product approved-bucket version v1 from the template (upload to S3 or paste).",
             "Create an IAM role dop-sc-launch that Service Catalog can assume, with permissions to create the bucket stack; add it as a launch constraint.",
             "Create an IAM role dop-developer with only Service Catalog end-user permissions, grant it access to the portfolio, and switch to it in the console.",
             "As dop-developer, launch the product and confirm the bucket is created even though the role can't create buckets directly.",
             "Run cfn-guard validate in CloudShell (pip install not needed: download the release binary) with a rule that requires versioning on every bucket, against the template and against a broken copy."],
            "The developer role provisions the approved bucket through Service Catalog, and Guard passes the good template and fails the broken one.",
            "Terminate the provisioned product, then delete the product, portfolio, constraint, both roles and the template bucket. Cost: free (Service Catalog has no charge for this lab)."),
    ],
    "quiz": {"focus": [
        "Service Catalog launch constraints",
        "Sharing a portfolio across an organization",
        "CDK Aspects and cdk-nag",
        "CloudFormation Guard in a pipeline",
        "SCPs vs IAM policies",
        "Control Tower controls (preventive, detective, proactive)",
        "Account Factory for Terraform",
        "Customizations for Control Tower",
        "Reacting to a new account with EventBridge",
        "Delegated administrators",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Configuration management and automation at scale",
    "lessons": [
        N("aws-devops.14", "Choosing configuration management: Systems Manager, AWS Config, AWS AppConfig and the end of AWS OpsWorks", 6,
          "Pick the right AWS service for each configuration management job: server state, resource compliance or application feature settings.",
          ["three different jobs: configuring what runs on servers, checking how AWS resources are configured, and changing application behaviour at runtime",
           "AWS Systems Manager for servers: State Manager associations, Run Command, Automation, Patch Manager, Distributor and Parameter Store",
           "AWS Config for resources: recording configuration history, rules, conformance packs and remediation",
           "AWS AppConfig for applications: feature flags and free-form configuration with validators, deployment strategies (linear, exponential) and rollback on CloudWatch alarms",
           "AWS OpsWorks (Chef and Puppet) reached end of life on 26 May 2024; existing playbooks and cookbooks move to Systems Manager (AWS-ApplyAnsiblePlaybooks, AWS-ApplyChefRecipes) or containers",
           "where CloudFormation and the CDK stop and configuration management starts",
           "exam clues: 'desired state on instances' points to State Manager; 'audit configuration over time' to AWS Config; 'feature flag without redeploying' to AppConfig"],
          "three columns (servers, resources, applications) with Systems Manager, AWS Config and AppConfig, and an OpsWorks card crossed out and pointing to Systems Manager.", ["D2"]),
        R("aws-ops.12", "AWS Systems Manager: managed nodes, Session Manager, Run Command and Parameter Store", exam=["D2", "D5"]),
        R("aws-ops.13", "Systems Manager Automation runbooks: AWS-owned and custom, approvals and rate control", exam=["D2", "D5"]),
        R("aws-ops.14", "Patch Manager, State Manager and maintenance windows", exam=["D2"]),
        N("aws-devops.16", "Fleet inventory, desired state and compliance with Systems Manager", 7,
          "Keep a large fleet in a known state: collect inventory, enforce configuration with State Manager, and report compliance across accounts and Regions.",
          ["the SSM Agent and the instance profile (AmazonSSMManagedInstanceCore) or Default Host Management Configuration that make an instance a managed node; hybrid activations for on-premises servers",
           "Inventory: applications, files, network configuration, Windows updates and custom inventory; Resource Data Sync to S3 for Athena queries across accounts",
           "State Manager associations: documents (AWS-RunShellScript, AWS-ApplyAnsiblePlaybooks, AWS-ConfigureAWSPackage), targets by tag, schedules and compliance severity",
           "Distributor packages for agents and software",
           "Compliance: patch and association compliance, and custom compliance items; viewing it in Explorer and in AWS Config",
           "Quick Setup and the unified Systems Manager console to configure host management across an organization",
           "rate controls (concurrency and error threshold) so a bad change doesn't hit every server at once"],
          "a fleet of servers reporting inventory to a central S3 bucket, a State Manager association re-applying a configuration on a schedule, and a compliance dashboard turning green.", ["D2", "D5"]),
        N("aws-devops.17", "Operational automation with code: AWS Lambda, the AWS SDKs and AWS Step Functions", 7,
          "Automate complex operational tasks with Lambda and the AWS SDKs, and coordinate multi-step, long-running or human-approved work with Step Functions.",
          ["when to code: tasks the console and managed runbooks don't cover, such as cleaning up untagged resources or rotating something on a schedule",
           "Lambda for operations: EventBridge Scheduler or rules as triggers, boto3 with paginators and retries, an execution role with least privilege, and idempotent design",
           "working across accounts and Regions: assume a role in each account, loop over Regions, use Organizations to list accounts",
           "Step Functions for operations: Standard workflows with retries and catch, Wait states, Map states over many accounts or resources, and SDK service integrations that call 200+ AWS services directly",
           "human approval with the callback pattern (.waitForTaskToken) and an SNS or email link",
           "Systems Manager Automation vs Step Functions: runbooks for instance and resource tasks, Step Functions for complex branching application workflows; they can call each other",
           "observability for automation: logs, X-Ray traces and failure alarms"],
          "a Step Functions graph: list accounts, Map over them, assume role, find untagged resources, wait for approval, delete, report; with a Lambda function at one step.", ["D2", "D5"]),
    ],
    "labs": [
        LAB("Lab: Enforce desired state and collect inventory with Systems Manager State Manager", 5, 35,
            ["Launch a t3.micro Amazon Linux 2023 instance with an instance profile that has AmazonSSMManagedInstanceCore, tagged Role=web; confirm it appears in Fleet Manager.",
             "Create a State Manager association using AWS-RunShellScript that installs and starts nginx, targeted by tag Role=web, every 30 minutes, with compliance severity HIGH.",
             "Set up Inventory collection for the instance (applications and network config) and view the installed applications.",
             "Stop nginx with Session Manager (sudo systemctl stop nginx), then apply the association now and confirm it starts again.",
             "Open Compliance and see the association's compliance status; break the script (a typo) and see it go non-compliant.",
             "Create a Resource Data Sync to an S3 bucket and list the inventory files written there."],
            "The association restores nginx after you stop it, inventory lists the packages, and compliance changes when the script breaks.",
            "Delete the association, the resource data sync, the S3 bucket and terminate the instance. Cost: under US$0.05 for an hour of a t3.micro."),
    ],
    "quiz": {"focus": [
        "Systems Manager vs AWS Config vs AppConfig",
        "What replaced OpsWorks",
        "Making an instance a managed node",
        "State Manager associations and schedules",
        "Inventory and Resource Data Sync",
        "Rate controls in Run Command and Automation",
        "AppConfig deployment strategies and rollback",
        "Lambda automations across accounts",
        "Step Functions Map and callback patterns",
        "Automation runbooks vs Step Functions",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "High availability and multi-Region designs",
    "lessons": [
        N("aws-devops.18", "Resilience from business requirements: SLAs, single points of failure and Multi-AZ by design", 7,
          "Turn availability and recovery requirements into a design, find single points of failure in a workload, and remove them with Multi-AZ patterns.",
          ["SLAs, SLOs and the maths of availability: 99.9% is about 8.8 hours of downtime a year, 99.99% about 53 minutes; serial dependencies multiply, redundancy adds",
           "AWS service SLAs and the shared responsibility for resilience: the workload's design decides its availability",
           "finding single points of failure: one instance, one AZ, one NAT gateway, a single-AZ database, a hard-coded IP, a manual step",
           "Multi-AZ patterns: an Auto Scaling group across three AZs behind a load balancer with cross-zone load balancing, RDS Multi-AZ, Aurora replicas, EFS regional file systems, DynamoDB and S3 by default",
           "static stability: run enough capacity in the remaining AZs to survive the loss of one without scaling first",
           "load balancer health checks and connection draining (deregistration delay) for zero-downtime instance replacement",
           "AWS Resilience Hub to assess an application against RTO and RPO targets, in one sentence"],
          "an architecture with a single EC2 instance and single-AZ database highlighted in red, then redrawn across three AZs with every red box gone.", ["D3"]),
        R("aws-net.07", "Elastic Load Balancing: Application, Network and Gateway Load Balancers", exam=["D3"]),
        R("aws-db.02", "Amazon Aurora: clusters, replicas, Serverless v2 and Global Database", exam=["D3"]),
        N("aws-devops.19", "Multi-Region designs: Route 53 failover, DynamoDB global tables, Aurora Global Database, S3 replication and CloudFront origin failover", 8,
          "Build active-passive and active-active multi-Region workloads with the AWS services that replicate data and route users between Regions.",
          ["why multi-Region: disaster recovery, latency for global users and data residency; the cost and complexity it adds",
           "data layer: DynamoDB global tables (multi-active, last-writer-wins; multi-Region strong consistency option), Aurora Global Database (one writer, typically under a second of lag, managed switchover and failover), RDS cross-Region read replicas, S3 Cross-Region Replication with Replication Time Control",
           "routing layer: Route 53 failover, latency, geolocation and weighted records with health checks; Amazon CloudFront origin groups for origin failover; AWS Global Accelerator for static anycast IPs",
           "compute layer: the same IaC deployed to each Region with StackSets or a pipeline, AMIs and images replicated, secrets replicated with Secrets Manager",
           "active-passive vs active-active: who takes writes, how conflicts are handled, and what users see during failover",
           "testing a Regional failover: Aurora switchover, Route 53 health check failure, and checking the application in the second Region",
           "Amazon Application Recovery Controller (ARC) readiness checks and routing controls in one sentence, covered with recovery"],
          "a world map with two Regions: DynamoDB global table arrows both ways, an Aurora writer and a secondary, S3 replication, and Route 53 sending users to the healthy Region.", ["D3"]),
        R("aws-net.13", "Amazon Route 53: hosted zones, records, alias, routing policies, health checks and query logging", exam=["D3", "D4"]),
    ],
    "labs": [
        LAB("Lab: Create a DynamoDB global table and test writes and reads in two Regions", 4, 25,
            ["Create a DynamoDB table dop-orders in us-east-1 with partition key orderId (on-demand capacity).",
             "Add a replica in us-west-2 to make it a global table (version 2019.11.21) and wait until the replica is ACTIVE.",
             "From CloudShell, put an item in us-east-1 and read it from us-west-2 with --region us-west-2; time how long it takes to appear.",
             "Update the same item in both Regions within a second and read the result to see last-writer-wins.",
             "Open the ReplicationLatency metric for the table in CloudWatch.",
             "Describe how Route 53 failover records with health checks would send users to us-west-2 if us-east-1 failed (write the record set as JSON, don't create it)."],
            "An item written in one Region is readable in the other within seconds, and the ReplicationLatency metric shows replication.",
            "Delete the replica, then the table. Cost: cents for on-demand requests and storage of a few items; replicated writes are billed per Region."),
    ],
    "quiz": {"focus": [
        "Availability of serial vs redundant components",
        "Finding single points of failure",
        "Static stability",
        "Cross-zone load balancing and deregistration delay",
        "DynamoDB global tables conflict handling",
        "Aurora Global Database switchover vs failover",
        "S3 Replication Time Control",
        "Route 53 failover vs latency routing",
        "CloudFront origin groups",
        "Active-passive vs active-active",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Scaling to meet demand",
    "lessons": [
        N("aws-devops.20", "EC2 Auto Scaling in depth: target tracking, step, scheduled and predictive scaling, warm pools and lifecycle hooks", 8,
          "Configure EC2 Auto Scaling groups that scale on the right metric, start fast, shut down cleanly and survive mixed instance capacity.",
          ["choosing a scaling metric: CPU, ALB RequestCountPerTarget, SQS backlog per instance as a custom metric; why the metric must move with load",
           "policies: target tracking (preferred), step scaling with alarms, simple scaling (legacy) and scheduled actions; predictive scaling forecasts from history",
           "warm-up, cooldown and instance maintenance policies",
           "lifecycle hooks: Pending:Wait and Terminating:Wait to install software or drain work, with EventBridge or SNS and complete-lifecycle-action; the heartbeat timeout",
           "warm pools of stopped or hibernated pre-initialised instances to cut scale-out time",
           "health checks: EC2 status vs ELB health checks on the group, health check grace period, and replacing unhealthy instances",
           "mixed instances policies with Spot and On-Demand, allocation strategies (price-capacity-optimized), capacity rebalancing; troubleshooting launches that fail (quota, capacity, bad AMI, launch template errors)"],
          "a load graph with capacity following it under target tracking, a lifecycle hook pausing an instance in Pending:Wait, and a warm pool of stopped instances joining in seconds.", ["D3", "D4"]),
        N("aws-devops.21", "Scaling containers and serverless: ECS capacity providers, Karpenter, Lambda concurrency and DynamoDB auto scaling", 7,
          "Scale container, serverless and data services automatically, and find the bottleneck when they don't scale.",
          ["Amazon ECS: Service Auto Scaling (target tracking on CPU, memory or ALB requests) for tasks, and capacity providers with managed scaling for EC2 capacity; Fargate removes the instance layer",
           "Amazon EKS: the Horizontal Pod Autoscaler for pods, Karpenter or the Cluster Autoscaler for nodes, and EKS Auto Mode which manages nodes for you",
           "AWS Lambda: concurrency scales by up to 1,000 per function every 10 seconds; reserved and provisioned concurrency; account concurrency quotas and throttling",
           "Amazon DynamoDB: on-demand vs provisioned with auto scaling (target utilisation), and hot partitions that scaling can't fix",
           "Amazon RDS storage auto scaling and Aurora replica auto scaling; Aurora Serverless v2 capacity units",
           "API Gateway throttling and caching, and SQS queues to absorb bursts",
           "finding the bottleneck: throttling metrics, queue age, pending pods or tasks, and service quotas"],
          "four lanes (ECS, EKS, Lambda, DynamoDB) each with a demand spike and its scaler responding, and one lane stuck on a quota until it is raised.", ["D3", "D4"]),
        R("aws-dev.47", "Caching for performance: Amazon CloudFront, API Gateway caching, ElastiCache and DAX", exam=["D3"]),
    ],
    "labs": [
        LAB("Lab: Scale an Auto Scaling group with target tracking and pause launches with a lifecycle hook", 1, 35,
            ["Create a launch template for t3.micro Amazon Linux 2023 with user data that installs stress-ng.",
             "Create an Auto Scaling group dop-asg in two subnets of the default VPC, min 1, desired 1, max 3, with a target tracking policy on average CPU at 50%.",
             "Add a launch lifecycle hook dop-launch-hook (Pending:Wait, heartbeat 300 seconds, default result ABANDON).",
             "Connect to the instance with Session Manager and run stress-ng --cpu 2 --timeout 600; watch the alarm and a scale-out.",
             "See the new instance wait in Pending:Wait, then complete the hook from CloudShell with aws autoscaling complete-lifecycle-action --lifecycle-action-result CONTINUE.",
             "Stop the stress test and watch scale-in; read the group's activity history."],
            "The group scales out on CPU, the new instance waits for the hook until you continue it, and scales back in afterwards.",
            "Delete the Auto Scaling group (force delete) and the launch template. Cost: under US$0.10 for the instances' run time."),
    ],
    "quiz": {"focus": [
        "Choosing a scaling metric",
        "Target tracking vs step scaling",
        "Predictive scaling",
        "Lifecycle hooks",
        "Warm pools",
        "ELB health checks on an Auto Scaling group",
        "ECS capacity providers",
        "Karpenter and the Horizontal Pod Autoscaler",
        "Lambda concurrency scaling and throttles",
        "DynamoDB auto scaling vs on-demand",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Disaster recovery and automated recovery",
    "lessons": [
        N("aws-devops.22", "Disaster recovery strategies: backup and restore, pilot light, warm standby and multi-site", 8,
          "Choose a disaster recovery strategy that meets a workload's RTO and RPO at the lowest cost, and know what each strategy keeps running in the recovery Region.",
          ["RTO (how long to recover) and RPO (how much data you can lose), set by the business",
           "backup and restore: hours of RTO, cheapest; backups copied to another Region and account; infrastructure rebuilt from IaC",
           "pilot light: data replicated and core infrastructure off or minimal; scale up on failover; tens of minutes",
           "warm standby: a smaller but working copy of the full stack serving no or little traffic; scale up; minutes",
           "multi-site active-active: full capacity in two or more Regions; near-zero RTO and RPO; highest cost",
           "the data mechanisms behind each: AWS Backup copies, S3 replication, Aurora Global Database, DynamoDB global tables, AWS Elastic Disaster Recovery for servers",
           "matching scenario wording to a strategy: 'RPO of 1 hour, RTO of 24 hours, lowest cost' is backup and restore; 'RTO of minutes, some cost acceptable' is warm standby"],
          "a slider from cheap to expensive with four strategies on it, each showing what runs in the second Region and its typical RTO and RPO.", ["D3"],
          analogy="Pilot light is the small flame in a gas boiler: almost nothing is burning, but the heating comes on fast when you turn it up."),
        R("aws-ops.15", "AWS Backup: backup plans, vaults, cross-Region and cross-account copies and Vault Lock", exam=["D3"]),
        N("aws-devops.23", "Automated recovery: health checks, EC2 automatic recovery, Route 53 ARC and AWS Elastic Disaster Recovery", 7,
          "Make workloads recover from failures without a person: replace failed instances, route around unhealthy targets and Regions, and fail over servers to another Region.",
          ["load balancers recovering from backend failure: health checks, unhealthy thresholds, and Auto Scaling replacing instances that ELB marks unhealthy",
           "EC2 automatic recovery (on by default for supported instances) and CloudWatch alarm actions to recover or reboot on StatusCheckFailed_System",
           "Route 53 health checks: endpoint, calculated and CloudWatch alarm-based checks; failover records that move DNS automatically",
           "Amazon Application Recovery Controller (ARC): zonal shift and zonal autoshift to move traffic away from an impaired AZ, readiness checks, routing controls and Region switch plans for multi-Region failover",
           "AWS Elastic Disaster Recovery: continuous block-level replication of servers into a low-cost staging area, launch templates, drills and failback",
           "runbooks for recovery: Systems Manager Automation documents that restore from backups or promote a replica",
           "testing recovery: game days, AWS Fault Injection Service experiments and recovery drills on a schedule"],
          "an unhealthy target removed from a load balancer and replaced, then an AZ turning red and ARC zonal shift moving traffic to the healthy AZs.", ["D3", "D5"]),
        R(f"{SCS}.31", "Testing the plan: game days, AWS Fault Injection Service and AWS Resilience Hub", exam=["D3"]),
    ],
    "labs": [
        LAB("Lab: Back up a DynamoDB table with AWS Backup and copy it to a second Region", 2, 30,
            ["Create a DynamoDB table dop-dr-items (on-demand) in us-east-1 and put five items in it.",
             "In AWS Backup, create a backup vault dop-vault-east in us-east-1 and a vault dop-vault-west in us-west-2.",
             "Create a backup plan dop-plan with a daily rule into dop-vault-east, a copy action to dop-vault-west, and 7-day retention; assign the table by resource ARN.",
             "Start an on-demand backup of the table with the copy to us-west-2 (or start a copy job once the backup completes).",
             "In us-west-2, restore the copied recovery point to a new table dop-dr-items-restored and scan it to confirm the five items.",
             "Write down the RPO this daily plan gives and how you would shorten it (continuous backups or point-in-time recovery)."],
            "A recovery point exists in both vaults and the restored table in us-west-2 holds the five items.",
            "Delete the restored table and the source table, delete the recovery points in both vaults, then the vaults and the backup plan. Cost: cents for a tiny backup and cross-Region copy."),
    ],
    "quiz": {"focus": [
        "RTO vs RPO",
        "Backup and restore vs pilot light",
        "Warm standby vs multi-site",
        "Choosing a strategy from RTO, RPO and cost",
        "AWS Backup cross-Region and cross-account copies",
        "EC2 automatic recovery",
        "Route 53 health checks and failover records",
        "ARC zonal shift",
        "AWS Elastic Disaster Recovery",
        "Testing recovery with FIS",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Monitoring, metrics and logs",
    "lessons": [
        R("aws-ops.05", "Amazon CloudWatch metrics: namespaces, dimensions, resolution, custom metrics and metric math", exam=["D4"]),
        R("aws-ops.06", "The CloudWatch agent: memory, disk and logs from EC2, Amazon ECS and Amazon EKS", exam=["D4"]),
        R("aws-ops.07", "CloudWatch alarms: states, evaluation, missing data, composite alarms and actions", exam=["D4"]),
        N("aws-devops.24", "CloudWatch at scale: metric streams, anomaly detection and Contributor Insights", 7,
          "Send CloudWatch metrics to other tools in near real time, alarm on unusual behaviour without fixed thresholds, and find the top contributors to a problem.",
          ["metric streams: continuous delivery of metrics through Amazon Data Firehose to S3 or to partner tools, in JSON or OpenTelemetry format, filtered by namespace; cross-account streams from a monitoring account",
           "metric streams vs GetMetricData polling vs cross-account observability",
           "anomaly detection: a model trained on up to two weeks of history that learns daily and weekly patterns; alarms on a band with a chosen width; excluding periods",
           "when anomaly detection beats a static threshold: traffic that changes by time of day",
           "Contributor Insights: rules over structured logs that rank the top-N contributors (IP addresses, API callers, error-producing hosts); built-in rules for DynamoDB and VPC Flow Logs",
           "metric math and metrics insights queries (SQL-like) for fleet-wide views",
           "high-resolution metrics and their cost, and alarms on metric math expressions"],
          "a request-rate graph with a grey anomaly band following daily peaks and one point outside it in red, then a Contributor Insights table ranking the noisiest clients.", ["D4"]),
        R("aws-ops.08", "CloudWatch Logs: log groups, retention, metric filters, subscriptions and Logs Insights", exam=["D4"]),
        N("aws-devops.25", "Real-time log processing: subscription filters, Kinesis, Firehose, Lambda, OpenSearch and central logging", 8,
          "Stream logs as they arrive to processing and analytics services, and centralise logs from many accounts and Regions.",
          ["subscription filters on a log group (up to two per group) and account-level subscription policies; destinations Kinesis Data Streams, Amazon Data Firehose, Lambda and Amazon OpenSearch Service",
           "cross-account log delivery: a CloudWatch Logs destination in the central account with a destination policy, wrapping a Kinesis stream or Firehose",
           "Kinesis Data Streams for real-time analysis with custom consumers (shards, retention, enhanced fan-out) vs Firehose for buffered delivery to S3, OpenSearch, Splunk or HTTP endpoints with optional Lambda transformation",
           "the log data format: gzip-compressed, base64-encoded batches that a Lambda consumer must decode",
           "S3 Event Notifications to process log files written to a bucket (for example, ELB or CloudFront logs) with Lambda and send them to OpenSearch or CloudWatch Logs",
           "CloudWatch cross-account observability and centralization rules that copy logs into a central account",
           "IAM roles CloudWatch Logs needs to write to Kinesis or Firehose"],
          "many accounts' log groups with subscription filters feeding a central Kinesis stream, then fanning into Firehose to S3 and a Lambda alerting on a pattern.", ["D4", "D5"]),
        N("aws-devops.26", "Storing and analysing logs: KMS encryption, retention, S3 lifecycle, Athena and Amazon Quick Sight", 7,
          "Store logs securely for the right length of time at the right cost, and analyse them with Logs Insights, Amazon Athena and dashboards.",
          ["encrypting log groups with a customer managed AWS KMS key (associate-kms-key) and the key policy that lets the CloudWatch Logs service principal use it",
           "log group retention settings and the Infrequent Access log class for logs you rarely query",
           "exporting or streaming logs to S3; S3 lifecycle to S3 Glacier storage classes; Object Lock for tamper-proof retention",
           "who can read logs: IAM permissions, resource policies on log groups, and data protection policies that mask sensitive data",
           "Amazon Athena over logs in S3: partitioned tables for CloudTrail, ALB and VPC Flow Logs, and partition projection",
           "CloudWatch Logs Insights for interactive queries and saved queries; filter and pattern syntax for metric and subscription filters",
           "dashboards: CloudWatch dashboards for operations and Amazon Quick Sight visualizations over Athena for trends and reports"],
          "a log's life: written to an encrypted log group, kept 30 days, exported to S3, moved to Glacier after 90 days, queried with Athena, charted in Quick Sight.", ["D4", "D6"]),
        R("aws-ops.09", "CloudWatch dashboards, cross-account observability and Amazon SNS notifications", exam=["D4"]),
    ],
    "labs": [
        LAB("Lab: Turn log events into a metric, alarm on an anomaly band and stream errors to Lambda", 6, 35,
            ["Create a log group /dop/app with 7-day retention and put log events from CloudShell in a loop: JSON lines with level INFO or ERROR and a latencyMs field.",
             "Create a metric filter on { $.level = \"ERROR\" } that publishes DOP/App ErrorCount, and another that publishes latencyMs as DOP/App Latency.",
             "Create an alarm on DOP/App Latency using anomaly detection (band width 2) with an SNS email notification.",
             "Create a Lambda function dop-log-reader that decodes the base64 gzip payload and prints each log event; add a subscription filter on the log group with pattern { $.level = \"ERROR\" } to the function.",
             "Send more events, including a burst of high latency; check the function's logs for decoded ERROR events and watch the anomaly band.",
             "Run a Logs Insights query that counts errors per minute and the p95 of latencyMs."],
            "The metric filters create DOP/App metrics, the Lambda function prints decoded ERROR events, and the Logs Insights query returns counts and p95 latency.",
            "Delete the subscription filter, function, alarm, SNS topic and subscription, metric filters and log groups. Cost: cents for custom metrics and the alarm."),
    ],
    "quiz": {"focus": [
        "Namespaces, dimensions and high resolution",
        "What the CloudWatch agent adds",
        "Metric filters",
        "Metric streams through Firehose",
        "Anomaly detection alarms",
        "Contributor Insights",
        "Subscription filters and their destinations",
        "Cross-account log centralisation",
        "Encrypting log groups with KMS",
        "Athena vs Logs Insights",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Tracing, events and automated remediation",
    "lessons": [
        R("aws-dev.44", "Tracing distributed applications: AWS X-Ray, OpenTelemetry and CloudWatch Application Signals", exam=["D4", "D5"]),
        R("aws-ops.11", "Amazon EventBridge: event buses, rules, patterns, input transformers and troubleshooting", exam=["D4", "D5"]),
        N("aws-devops.27", "Operational events: AWS Health, CloudTrail and EventBridge with fan-out, queue and workflow patterns", 7,
          "Capture operational events from AWS Health, CloudTrail and services, and build reliable event processing that notifies people and takes action.",
          ["AWS Health: account-specific events (scheduled maintenance, retirements, issues) in the Health Dashboard, the organizational view with a delegated administrator, and Health events in EventBridge",
           "CloudTrail management events as EventBridge events (AWS API Call via CloudTrail) and service events (EC2 state change, CodePipeline execution state change, ECS task state change)",
           "fan-out: one event to SNS to many subscribers, or one rule with up to five targets; cross-account and cross-Region event buses",
           "queueing for reliability: SQS between EventBridge and a consumer, dead-letter queues on rule targets, and retry policies",
           "streaming: Kinesis Data Streams for ordered, high-volume event processing and replay",
           "workflows: Step Functions as a rule target for multi-step responses; AWS User Notifications for human-friendly alerts in the console and chat",
           "archive and replay of events for testing and recovery"],
          "AWS Health, CloudTrail and EC2 events entering an EventBridge bus, then three paths: SNS fan-out to email and chat, SQS into a Lambda consumer with a DLQ, and a Step Functions workflow.", ["D5"]),
        R("aws-ops.01", "AWS Config: recording, rules, conformance packs, aggregators and remediation", exam=["D4", "D5", "D6"]),
        N("aws-devops.28", "AWS Config remediation at scale: custom rules, automatic remediation and organization conformance packs", 7,
          "Detect and fix non-compliant resources automatically across an organization with AWS Config rules, remediation actions and conformance packs.",
          ["rule types: managed rules, custom Lambda rules and custom Guard (policy) rules; change-triggered vs periodic evaluation; proactive evaluation before deployment",
           "remediation: an SSM Automation document attached to a rule (for example AWS-EnableS3BucketEncryption, AWS-DisableS3BucketPublicReadWrite), the automation assume role, parameters from the resource ID, retries and rate limits",
           "manual vs automatic remediation, and why automatic remediation should be tested on a few accounts first",
           "organization rules and organization conformance packs deployed from the management or delegated administrator account; aggregators for a central view",
           "EventBridge on Config compliance change events for notifications or custom fixes",
           "remediating non-desired state beyond Config: Systems Manager State Manager re-applying configuration, Auto Scaling replacing instances",
           "cost control: recording only the resource types you need and periodic recording"],
          "an S3 bucket turning non-compliant, a Config rule triggering an SSM Automation remediation, and the bucket turning compliant; repeated across accounts by an organization conformance pack.", ["D5", "D6"]),
    ],
    "labs": [
        LAB("Lab: Remediate an S3 setting automatically with AWS Config and alert with EventBridge", 5, 35,
            ["Turn on AWS Config recording for S3 buckets only (if it isn't on) with a delivery bucket.",
             "Add the managed rule s3-bucket-versioning-enabled.",
             "Create an IAM role dop-remediation that Systems Manager Automation can assume, with s3:PutBucketVersioning.",
             "Attach automatic remediation to the rule with the AWS-ConfigureS3BucketVersioning document, BucketName from RESOURCE_ID, VersioningState Enabled and the role.",
             "Create an EventBridge rule for Config Rules Compliance Change events from this rule that sends to an SNS email topic.",
             "Create a new bucket without versioning; watch it go NON_COMPLIANT, receive the email, and see the remediation turn versioning on and the bucket go COMPLIANT."],
            "The new bucket becomes compliant without manual action, and an email arrives for the compliance change.",
            "Delete the rule and remediation, the EventBridge rule, the SNS topic, the role, the test bucket; stop the recorder if you turned it on for this lab. Cost: cents for Config rule evaluations."),
    ],
    "quiz": {"focus": [
        "Annotations vs metadata in traces",
        "X-Ray end of support and OpenTelemetry",
        "AWS Health organizational view",
        "Catching API calls with EventBridge",
        "Dead-letter queues on EventBridge targets",
        "Fan-out with SNS vs multiple rule targets",
        "Config change-triggered vs periodic rules",
        "Automatic remediation with SSM Automation",
        "Organization conformance packs",
        "Proactive Config evaluation",
    ]},
})

# ------------------------------------------------------------------------------------------------ 14
S.append({
    "title": "Troubleshooting and root cause analysis",
    "lessons": [
        N("aws-devops.29", "Troubleshooting failed deployments: CodePipeline, CodeBuild, CodeDeploy and CloudFormation", 8,
          "Find why a pipeline or deployment failed, from the failing action down to the exact log line, and fix the most common causes.",
          ["start at the pipeline: which stage and action failed, the execution summary, and the link into the action's details",
           "CodeBuild: phase details, the build log in CloudWatch Logs, exit codes, missing permissions in the service role, VPC builds without a route to the internet or endpoints, Docker in builds needing privileged mode",
           "CodeDeploy on EC2: the failing lifecycle event, the agent logs (/var/log/aws/codedeploy-agent/ and the deployment's scripts log), an agent not installed or not running, a missing instance profile to read S3, scripts timing out",
           "CodeDeploy for ECS and Lambda: failed BeforeAllowTraffic or AfterAllowTraffic hooks, alarms triggering rollback, ECS tasks failing health checks",
           "CloudFormation: stack events (the first CREATE_FAILED is the cause), UPDATE_ROLLBACK_FAILED and continue-update-rollback with resources to skip, DELETE_FAILED on non-empty buckets, insufficient capabilities",
           "CloudWatch Synthetics canaries failing after a deploy as a signal to roll back",
           "a fixed order: read the failing action, its logs, the role's permissions in CloudTrail, then recent changes"],
          "a red pipeline stage clicked open to a CodeDeploy deployment, the failed ValidateService hook, and the agent log line that explains it; then a CloudFormation event list with the first failure highlighted.", ["D5", "D1"]),
        N("aws-devops.30", "Troubleshooting scaling and containers: Auto Scaling activities, ECS task failures and EKS pods", 7,
          "Diagnose why instances, tasks or pods don't launch, keep restarting or don't scale, using the right activity histories, events and logs.",
          ["Auto Scaling: activity history and status messages (insufficient capacity, quota exceeded, invalid launch template, AMI not found), suspended processes, health check grace period too short",
           "scaling that doesn't happen: alarms in INSUFFICIENT_DATA, the wrong metric, cooldowns, max capacity reached",
           "Amazon ECS: stopped task reasons (CannotPullContainerError, essential container exited, ResourceInitializationError for secrets, OutOfMemory), service events, and tasks that fail ALB health checks",
           "ECS networking and permissions: task execution role vs task role, awsvpc ENIs and subnet IP exhaustion, pulling from ECR in private subnets (VPC endpoints)",
           "Amazon EKS: pod status (Pending for unschedulable, CrashLoopBackOff, ImagePullBackOff), kubectl describe and events, node group and Karpenter logs, IAM roles for service accounts and EKS Pod Identity",
           "Container Insights with enhanced observability for ECS and EKS metrics and logs",
           "a habit: read the event or status message first; it usually names the cause"],
          "three panels: an Auto Scaling activity message 'insufficient capacity', an ECS stopped task 'CannotPullContainerError', and a pod in ImagePullBackOff, each with its fix.", ["D5", "D3"]),
        N("aws-devops.31", "Root cause analysis on AWS: Systems Manager OpsCenter, CloudWatch investigations and AWS Health", 7,
          "Run a structured incident investigation on AWS, from detection to root cause and follow-up actions, with the services AWS provides for it.",
          ["first question in an incident: is it us or AWS? AWS Health events for affected resources, and the Health Dashboard",
           "correlating signals: CloudWatch alarms, metrics, Logs Insights, X-Ray or OpenTelemetry traces and recent changes in CloudTrail and AWS Config",
           "CloudWatch investigations: an AI-assisted investigation that gathers related metrics, logs, deployments and Health events, suggests hypotheses and can produce an incident report",
           "Systems Manager OpsCenter: OpsItems created from alarms or EventBridge events, with related resources, runbooks to run and deduplication",
           "Incident Manager closed to new customers on 7 Nov 2025; for new setups AWS recommends OpsCenter and partner paging tools such as PagerDuty",
           "root cause analysis methods: timeline, five whys, contributing factors, and post-incident reviews (correction of error) with action items",
           "turning findings into automation: alarms, runbooks and tests that stop the same incident happening again"],
          "an incident timeline: an alarm fires, an OpsItem opens, a CloudWatch investigation links a deployment and a throttling metric, the root cause is found, and follow-up actions are listed.", ["D5"]),
        R("aws-dev.45", "Troubleshooting AWS applications: errors, throttling, timeouts, permissions and failed deployments", exam=["D5"]),
    ],
    "labs": [
        LAB("Lab: Find and fix three failures: a CodeBuild build, a CloudFormation stack and an Auto Scaling launch", 1, 40,
            ["Create a CodeBuild project from an S3 source whose buildspec runs a command that exits 1 and writes to an S3 bucket the service role can't access; run it and use the phase details and the log to find both problems; fix them.",
             "Create a CloudFormation stack with two resources where the second has an invalid property value; read the stack events to find the first CREATE_FAILED and its reason; fix and recreate.",
             "Create a launch template that references a non-existent AMI ID and an Auto Scaling group using it; read the activity history message; point the template at a valid AMI and watch the launch succeed.",
             "For each failure, write one line: the symptom, where you found the cause, and the fix.",
             "Use CloudTrail Event history to find the AccessDenied event for the CodeBuild role.",
             "Optional: open a CloudWatch investigation from the CodeBuild failure if the feature is available in your Region."],
            "All three failures are diagnosed from their own logs or events and fixed, with a one-line note for each.",
            "Delete the CodeBuild project, the bucket, the stacks, the Auto Scaling group and the launch template. Cost: cents."),
    ],
    "quiz": {"focus": [
        "Where to look first when a pipeline fails",
        "CodeBuild in a VPC without internet",
        "CodeDeploy agent logs",
        "Fixing UPDATE_ROLLBACK_FAILED",
        "Auto Scaling launch failures",
        "ECS task execution role vs task role",
        "CannotPullContainerError in private subnets",
        "EKS pods in Pending",
        "CloudWatch investigations",
        "OpsCenter vs Incident Manager today",
    ]},
})

# ------------------------------------------------------------------------------------------------ 15
S.append({
    "title": "Identity and access management at scale",
    "lessons": [
        R("aws-iam.02", "AWS IAM Identity Center: workforce sign-in, permission sets and identity providers", exam=["D6"]),
        R("aws-iam.04", "How AWS evaluates a request: explicit deny, SCPs, RCPs, permissions boundaries and session policies", exam=["D6"]),
        R(f"{SCS}.07", "Permissions boundaries and session policies: delegating safely", exam=["D6"]),
        R(f"{SCS}.08", "Cross-account access: role trust policies, resource policies and the confused deputy", exam=["D6"]),
        R(f"{SCS}.09", "ABAC and RBAC on AWS: tags, principal tags and session tags", exam=["D6"]),
        R(f"{SCS}.57", "Secrets and certificates: Secrets Manager rotation, Parameter Store and AWS Private CA", exam=["D6"]),
    ],
    "labs": [
        LAB("Lab: Delegate role creation safely with a permissions boundary", 3, 30,
            ["Create a managed policy dop-boundary that allows only s3:GetObject, s3:PutObject and logs:* actions.",
             "Create an IAM role dop-team-admin that can create roles and attach policies only when the new role has the dop-boundary permissions boundary (iam:PermissionsBoundary condition) and can't edit or delete the boundary policy.",
             "Assume dop-team-admin in CloudShell (aws sts assume-role) and create a role dop-app-role with AdministratorAccess attached and the boundary set.",
             "Try to create a role without the boundary and see the AccessDenied.",
             "Simulate dop-app-role with the IAM policy simulator: s3:PutObject is allowed, ec2:RunInstances is denied by the boundary despite AdministratorAccess.",
             "Use IAM Access Analyzer to generate a least-privilege policy from CloudTrail activity for one role (or validate dop-boundary with policy checks)."],
            "The delegated admin can only create bounded roles, and the simulator shows the boundary capping AdministratorAccess.",
            "Delete dop-app-role, dop-team-admin and the dop-boundary policy. Cost: free."),
    ],
    "quiz": {"focus": [
        "Identity Center permission sets",
        "Explicit deny and policy evaluation",
        "SCPs never grant permissions",
        "Permissions boundaries for delegation",
        "Session policies",
        "Role trust policies and external IDs",
        "ABAC with tags",
        "Automating secret rotation",
        "Machine identities: roles not access keys",
        "MFA conditions in policies",
    ]},
})

# ------------------------------------------------------------------------------------------------ 16
S.append({
    "title": "Security controls and data protection",
    "lessons": [
        R("aws-security.02", "AWS Security Hub: security standards, findings and automation", exam=["D6"]),
        N("aws-devops.32", "Security controls across accounts and Regions: Security Hub central configuration, Control Tower controls and automated response", 8,
          "Apply and enforce security controls automatically in every account and Region of an organization, and respond to findings without manual work.",
          ["the layers: preventive (SCPs, RCPs, declarative policies), proactive (CloudFormation Hooks, Control Tower proactive controls), detective (Config rules, Security Hub controls) and responsive (automation)",
           "Security Hub with a delegated administrator: central configuration policies that turn on standards and controls per OU, cross-Region aggregation, and new accounts covered automatically",
           "Control Tower controls (mandatory, strongly recommended, elective) applied to OUs; the Control Catalog",
           "automated response: Security Hub automation rules (update or suppress findings), EventBridge rules on findings to Lambda, Step Functions or SSM Automation, and Automated Security Response on AWS",
           "Systems Manager across accounts: Quick Setup and Automation in multiple accounts and Regions to apply fixes",
           "GuardDuty, Inspector, Macie and Detective turned on organization-wide through delegated administrators with auto-enable",
           "defense in depth: combining ACM certificates, AWS WAF, AWS Shield, security groups, network ACLs and AWS Network Firewall in front of a workload"],
          "an organization tree with policies flowing down to every account, findings flowing up to a Security Hub administrator, and an EventBridge rule triggering an automated fix.", ["D6", "D2"]),
        R("aws-security.03", "AWS WAF: web ACLs, managed rule groups, rate-based rules and bot control", exam=["D6"]),
        R(f"{SCS}.39", "AWS Network Firewall and Route 53 Resolver DNS Firewall", exam=["D6"]),
        R("aws-security.04", "AWS KMS: keys, key policies, grants and envelope encryption", exam=["D6"]),
        R(f"{SCS}.50", "Requiring encryption in transit: TLS policies, ACM and aws:SecureTransport", exam=["D6"]),
        R(f"{SCS}.25", "Amazon Macie: discovering sensitive data in S3", exam=["D6"]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Preventive, proactive, detective and responsive controls",
        "Security Hub central configuration",
        "Security Hub automation rules",
        "Responding to findings with EventBridge",
        "Control Tower control types",
        "AWS WAF rate-based rules",
        "Network Firewall vs security groups",
        "KMS key policies and grants",
        "Enforcing TLS with aws:SecureTransport",
        "Macie automated sensitive data discovery",
    ]},
})

# ------------------------------------------------------------------------------------------------ 17
S.append({
    "title": "Security monitoring and auditing",
    "lessons": [
        R("aws-ops.02", "AWS CloudTrail: trails, organization trails, data events, integrity and CloudTrail Lake", exam=["D6", "D4"]),
        R("aws-security.01", "Amazon GuardDuty: threat detection, protection plans and runtime monitoring", exam=["D6"]),
        R(f"{SCS}.45", "Amazon Inspector: vulnerability scanning for EC2, container images and Lambda", exam=["D6", "D4"]),
        R("aws-iam.05", "IAM Access Analyzer: external access, unused access and policy checks", exam=["D6"]),
        N("aws-devops.33", "Detecting security events: exposed access keys, public buckets, drift and anomalous API activity", 7,
          "Detect and alert on the most common cloud security threats automatically, and know which AWS service catches each one.",
          ["exposed access keys: the AWSCompromisedKeyQuarantine managed policy AWS attaches, the AWS Health event, GuardDuty credential findings; respond by deactivating the key, checking CloudTrail and rotating",
           "public or unencrypted S3 buckets: Block Public Access at the account level, Config rules, Security Hub controls, Access Analyzer for S3 and Macie",
           "insecure web traffic: HTTP listeners, old TLS policies and missing aws:SecureTransport; Config rules and Security Hub controls flag them",
           "drift: CloudFormation drift detection and Config configuration history show manual changes to managed resources",
           "anomalous API activity: GuardDuty anomaly findings, CloudTrail Insights for unusual API call volumes and error rates, and root user activity alerts with EventBridge",
           "VPC Flow Logs for unexpected traffic, analysed with Athena or Contributor Insights",
           "alerting paths: EventBridge rules on GuardDuty, Security Hub, Health and CloudTrail events to SNS, chat or automation"],
          "a grid of threats (leaked key, public bucket, HTTP traffic, drift, odd API calls) each mapped to the service that detects it and the EventBridge alert that fires.", ["D6", "D5"]),
        R(f"{SCS}.35", "Scoping and root cause: validating findings and investigating with Amazon Detective", exam=["D6", "D5"]),
    ],
    "labs": [
        LAB("Lab: Route GuardDuty sample findings and root sign-in alerts to email with EventBridge", 5, 30,
            ["Turn on Amazon GuardDuty in us-east-1 (30-day free trial for new accounts) and generate sample findings.",
             "Create an SNS topic dop-security with your email and confirm the subscription.",
             "Create an EventBridge rule for GuardDuty Finding events with severity >= 7 that sends to the topic, with an input transformer that writes the finding type, severity and account in one sentence.",
             "Generate sample findings again and receive the high-severity emails only.",
             "Create a second rule for AWS Console Sign In via CloudTrail events where userIdentity.type is Root, to the same topic (the trail must exist; the default event history doesn't feed EventBridge for sign-in events in other Regions, so use us-east-1).",
             "Turn on CloudFormation drift detection for any stack you still have and note the result."],
            "High-severity GuardDuty sample findings arrive as one-line emails, and the root sign-in rule is in place.",
            "Archive or delete the sample findings, suspend or disable GuardDuty if you don't want the trial, delete both rules and the SNS topic. Cost: free during the GuardDuty trial."),
    ],
    "quiz": {"focus": [
        "Organization trails and CloudTrail Lake",
        "CloudTrail Insights",
        "GuardDuty finding routing",
        "Amazon Inspector scan types",
        "IAM Access Analyzer unused access",
        "Responding to an exposed access key",
        "Detecting public S3 buckets",
        "CloudFormation drift detection",
        "Alerting on root user sign-in",
        "Amazon Detective for investigation",
    ]},
})

# ------------------------------------------------------------------------------------------------ 18
S.append({
    "title": "Final review and exam strategy",
    "lessons": [
        L("Picking the right AWS service: the DOP-C02 service-matching drill", 8,
          "Match common DevOps scenarios to the AWS service or feature the exam expects, and spot the distractor services.",
          ["pipelines: CodePipeline V2 vs CodeBuild webhooks vs AFT pipelines; CodeConnections; cross-account KMS keys",
           "deployments: CodeDeploy for EC2 and Lambda, ECS native blue/green and canary, Elastic Beanstalk immutable, instance refresh",
           "IaC and configuration: CloudFormation helper scripts vs custom resources vs StackSets; Service Catalog; Systems Manager State Manager vs AWS Config vs AppConfig; OpsWorks answers are legacy",
           "resilience: Multi-AZ vs multi-Region; DynamoDB global tables vs Aurora Global Database; backup and restore vs pilot light vs warm standby vs multi-site; ARC and Elastic Disaster Recovery",
           "monitoring: metric filters vs subscription filters vs metric streams; anomaly detection; Logs Insights vs Athena; X-Ray and OpenTelemetry",
           "events and response: EventBridge vs SNS vs SQS vs Kinesis; Config remediation vs State Manager; OpsCenter",
           "security: SCPs vs permissions boundaries; Security Hub vs GuardDuty vs Inspector vs Macie vs Detective vs Access Analyzer",
           "reading the constraint words: least operational overhead, most cost-effective, minimal downtime, fewest changes"],
          "a rapid-fire grid of scenario cards flipping to reveal the matching AWS service, with distractors crossed out.", ["D1", "D2", "D3", "D4", "D5", "D6"]),
        L("Final review: SDLC automation, IaC and resilience (Domains 1 to 3)", 8,
          "Recall the most tested facts and traps of Domains 1, 2 and 3 in one pass before the exam.",
          ["pipelines: sources and triggers, V2 execution modes and stage conditions, cross-account artifacts with a customer managed KMS key, secrets in builds",
           "testing: report groups, exit codes, coverage gates, Synthetics canaries, Inspector SBOM scans",
           "artifacts: CodeArtifact upstreams and origin controls, ECR replication and pull through cache, Image Builder pipelines",
           "deployments: CodeDeploy configurations and hooks, Lambda traffic shifting, ECS circuit breaker and native blue/green, Beanstalk policies, instance refresh",
           "IaC: cfn-init and cfn-signal, update policies, custom resources, macros, nested stacks vs exports, Hooks, StackSets, drift",
           "accounts and configuration: Control Tower, AFT and CfCT, Service Catalog, Systems Manager State Manager, Inventory and Automation, Step Functions",
           "resilience: SPOFs, static stability, multi-Region data services, scaling policies and lifecycle hooks, DR strategies, ARC and Elastic Disaster Recovery"],
          "three columns of rapid recall cards, one per domain, with the trap on the back of each card.", ["D1", "D2", "D3"]),
        L("Final review: monitoring, incident response and security (Domains 4 to 6)", 8,
          "Recall the most tested facts and traps of Domains 4, 5 and 6 in one pass before the exam.",
          ["metrics: namespaces and dimensions, the CloudWatch agent, alarms and missing data, anomaly detection, metric streams, Contributor Insights",
           "logs: retention and KMS, metric filters, subscription filters to Kinesis, Firehose, Lambda and OpenSearch, cross-account centralisation, Logs Insights and Athena",
           "events: AWS Health organizational view, CloudTrail events in EventBridge, DLQs, fan-out, Step Functions responses",
           "remediation and troubleshooting: Config automatic remediation, conformance packs, failed deployments and rollbacks, ECS and EKS failures, OpsCenter and CloudWatch investigations",
           "identity: Identity Center, policy evaluation, SCPs, permissions boundaries, session policies, cross-account roles, ABAC, secret rotation",
           "security services: Security Hub central configuration, GuardDuty, Inspector, Macie, Detective, Access Analyzer, WAF, Network Firewall, KMS and ACM",
           "common threats and their detectors: exposed keys, public buckets, insecure traffic, drift, anomalous API calls"],
          "three columns of rapid recall cards, one per domain, with the trap on the back of each card.", ["D4", "D5", "D6"]),
        R("core-exam.04", "Answering scenario questions: keywords and elimination"),
        R("core-exam.06", "Using mock tests well: review, gap list and retake"),
        R("core-exam.07", "Exam day: online proctoring checklist and time management"),
        R("core-exam.08", "After you pass: badge, LinkedIn, resume and renewals"),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Choosing a deployment strategy from a scenario",
        "Choosing an IaC feature from a scenario",
        "Choosing a DR strategy from RTO and RPO",
        "Choosing a log processing path",
        "Choosing an event processing service",
        "Choosing a remediation mechanism",
        "Choosing a security service",
        "Least operational overhead answers",
        "Legacy services in answer options",
        "Time management for 75 questions in 180 minutes",
    ]},
})

OUTLINE = {
    "slug": SLUG,
    "title": "AWS Certified DevOps Engineer – Professional (DOP-C02) Exam Prep",
    "subtitle": "Automate delivery, infrastructure, resilience, monitoring, incident response and security on AWS, and pass the AWS Certified DevOps Engineer - Professional (DOP-C02) exam",
    "level": "advanced",
    "project": "A set of DevOps building blocks in your own AWS account: a V2 pipeline with tests, coverage gates and approvals, a "
               "CodeArtifact proxy, a Lambda canary that rolls back on an alarm, a stack that waits for cfn-signal, an approved "
               "Service Catalog product, a fleet kept in desired state by Systems Manager, a DynamoDB global table and a "
               "cross-Region backup, an Auto Scaling group with a lifecycle hook, log metrics with an anomaly alarm and a "
               "subscription, Config auto-remediation, a permissions boundary and security alerts, all cleaned up",
    "prerequisites": [],
    "exam": {"code": "DOP-C02", "domains": [
        {"tag": "D1", "name": "SDLC Automation", "weight": "22%"},
        {"tag": "D2", "name": "Configuration Management and IaC", "weight": "17%"},
        {"tag": "D3", "name": "Resilient Cloud Solutions", "weight": "15%"},
        {"tag": "D4", "name": "Monitoring and Logging", "weight": "15%"},
        {"tag": "D5", "name": "Incident and Event Response", "weight": "14%"},
        {"tag": "D6", "name": "Security and Compliance", "weight": "17%"},
    ]},
    "page": {
        "description": (
            "<p>Prepare for the <strong>AWS Certified DevOps Engineer – Professional (DOP-C02)</strong> exam with short video "
            "lessons that explain, in plain English, how experienced teams automate software delivery and operations on AWS: "
            "CodePipeline, CodeBuild and CodeDeploy across accounts, testing and security scans in the pipeline, artifacts and "
            "golden images, blue/green and canary deployments for EC2, containers and Lambda, CloudFormation, the CDK and "
            "Service Catalog, Control Tower and account vending, Systems Manager at scale, multi-Region resilience, scaling and "
            "disaster recovery, CloudWatch metrics, logs and events, automated remediation, troubleshooting, and identity and "
            "security controls across an organization.</p>"
            "<p>The course follows the six domains of the official exam guide and teaches the current state of each service, "
            "including what has changed since the guide was written (the end of AWS OpsWorks and CodeGuru Security, Amazon ECS "
            "native blue/green and canary deployments, and the move from Incident Manager to OpsCenter). Every section ends "
            "with a quiz, hands-on labs run in your own AWS account with cost notes and clean-up, and the course closes with a "
            "service-matching drill, a domain-by-domain review and exam-day strategy. Two full practice exams are available as "
            "a mock-test pack.</p>"
        ),
        "highlights": [
            "Follows the six domains and weights of the official DOP-C02 exam guide",
            "Short video lessons, each tagged with its exam domain",
            "A 10-question quiz with explained answers after every section",
            "13 hands-on labs in your own AWS account, with cost notes and clean-up steps",
            "Current AWS: ECS native blue/green and canary, CodePipeline V2, OpsWorks and CodeGuru Security replacements",
            "A service-matching drill and a final review of every domain",
        ],
        "who_this_is_for": [
            "Anyone preparing for the AWS Certified DevOps Engineer – Professional (DOP-C02) exam",
            "DevOps, platform and cloud engineers who run delivery pipelines and production workloads on AWS",
            "Holders of an AWS Associate certification (Developer, CloudOps or Solutions Architect) moving to professional level",
        ],
        "prerequisites": [
            "Working AWS experience: IAM, EC2, VPC basics, S3 and the AWS CLI (an AWS Associate certification helps)",
            "Comfort with Git, a scripting language (examples use Python and Bash) and YAML or JSON templates",
            "An AWS account for the labs (most cost cents; every lab has clean-up steps)",
        ],
        "learning_outcomes": [
            "Build multi-account CI/CD pipelines with CodePipeline V2, CodeBuild, CodeDeploy and CodeConnections",
            "Add unit, integration, load and security tests to pipelines with gates that stop bad releases",
            "Deploy safely to EC2, Amazon ECS, Amazon EKS and AWS Lambda with blue/green, canary and immutable strategies",
            "Write and govern infrastructure as code with CloudFormation, AWS SAM, the AWS CDK, StackSets and Service Catalog",
            "Automate accounts and fleets with Control Tower, AFT, Systems Manager, Lambda and Step Functions",
            "Design highly available, scalable and recoverable workloads across AZs and Regions to meet RTO and RPO",
            "Collect, analyse and act on metrics, logs, traces and events with CloudWatch, EventBridge and AWS Config",
            "Apply identity, security controls and auditing at scale with IAM, Security Hub, GuardDuty and CloudTrail",
        ],
        "seo_title": "AWS Certified DevOps Engineer Professional (DOP-C02) Exam Prep",
        "seo_description": "Prepare for AWS DOP-C02: CodePipeline, CodeDeploy, CloudFormation, CDK, Systems Manager, Control Tower, CloudWatch, EventBridge, DR and security, with quizzes and labs.",
        "tools": ["AWS CodePipeline", "AWS CodeDeploy", "AWS CloudFormation", "AWS Systems Manager", "Amazon CloudWatch", "AWS Security Hub"],
    },
    "sections": S,
    "notes": [
        "Built from the official exam guide (generator/inputs/exam-guides/aws-devops-engineer-professional-exam-prep.md, read 23 Dec 2026): six domains 22/17/15/15/14/17%, 75 questions (65 scored), 180 minutes, pass 750. DOP-C02 is the current version. Use the guide's product names and say 'check the current AWS documentation' for prices, quotas, Region availability and console paths.",
        "Teach the current state (checked 23 Dec 2026): AWS OpsWorks reached end of life on 26 May 2024 (Systems Manager instead); Systems Manager Incident Manager closed to new customers on 7 Nov 2025 (OpsCenter and partner paging tools); Amazon CodeGuru Security discontinued on 20 Nov 2025 (Amazon Inspector code security); AWS CodeCommit generally available again since 24 Nov 2025; CodeStar Connections is AWS CodeConnections; Amazon ECS has native blue/green (July 2025) and linear and canary (October 2025) deployments; X-Ray SDKs and daemon end of support 25 Feb 2027 (OpenTelemetry); Kinesis Data Firehose is Amazon Data Firehose; QuickSight is Amazon Quick Sight; Inspector Classic assessment templates are retired. State a status in one plain sentence; never present a preview as available.",
        "The exam is professional level: long scenario questions where several answers would work and the best one meets every constraint (least operational overhead, most cost-effective, minimal downtime, multi-account scale). Lessons explain how something works, how to automate it, how to troubleshoot it, and the exam traps (in the reading text's Exam tips).",
        "Examples use the AWS CLI, Python with boto3, Bash and YAML (buildspec, AppSpec, CloudFormation). Use realistic names (orders, payments, web) and never real account IDs, keys or emails (use 111122223333 and example.com).",
        "Labs run in the learner's own AWS account in us-east-1 (and us-west-2 where a second Region is needed), in the console and AWS CloudShell (AWS CLI, Python, boto3, AWS SAM CLI; no Docker). Every lab states its cost and ends with clean-up. Never use NAT gateways, RDS or Aurora instances, ElastiCache clusters, EKS clusters, OpenSearch domains or provisioned concurrency in a lab (cost); EC2 only as t3.micro or t4g.micro for under an hour.",
        "New shared lessons aws-devops.01 to aws-devops.33 (registered in generator/inputs/aws-associate-shared.md, wm-content #49): write them course-neutral, with no 'in this course' and no exam framing in the video script; the reading text may end with Exam tips. Reused as written: core-exam.02, .03, .04, .06, .07, .08, core-cicd.03, .05, .06, aws-dev.31, .32, .33, .34, .36, .37, .38, .39, .44, .45, .47, aws-ops.01, .02, .05-.09, .11-.17, aws-iam.02, .04, .05, .06, aws-security.01-.04, aws-net.07, .13, aws-db.02, and the Security Specialty lessons .02, .07, .08, .09, .13, .14, .25, .31, .35, .39, .45, .50, .57.",
    ],
    "source": "planned in a Claude session from the official exam guide; content written in Claude Code sessions (owner, 22 Dec)",
}


def main() -> int:
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
