# AWS Certified AI Practitioner (AIF-C01): exam guide

Source: AWS, "AWS Certified AI Practitioner (AIF-C01) Exam Guide"
(docs.aws.amazon.com/aws-certification/latest/ai-practitioner-01/ai-practitioner-01.html and its domain, in-scope
services, out-of-scope services and revisions pages), and the certification page
aws.amazon.com/certification/certified-ai-practitioner. Read on 22 Dec 2026; the revisions page lists versions 1.0
(26 Mar 2026), 1.1 (30 Apr 2026) and 1.2 (29 Oct 2026). The domain names, weights, task statements, objectives and
service lists below are transcribed from the guide. The exam facts come from the guide and the certification page and
change, so lessons must tell learners to check them there. AWS publishes guide updates about one month before they
reach the exam.

**Exam facts (22 Dec 2026):** foundational level. 65 questions: 50 scored and 15 unscored (the unscored ones are not
identified). Question types in the guide: multiple choice (one correct answer of four) and multiple response (two or
more correct answers of five or more). 90 minutes. Scaled score 100 to 1,000, pass mark 700; scoring is compensatory
(no per-domain pass needed); unanswered questions count as wrong and there is no penalty for guessing. US$100
(see AWS's exam pricing page for local currency). Pearson VUE test centre or online proctored. Languages include
English, Japanese, Korean, Simplified and Traditional Chinese, French, Spanish, Portuguese (Brazil) and Arabic.
Valid for 3 years; recertify by passing the latest version, or by earning AWS Certified Machine Learning Engineer -
Associate.

**Who it is for:** individuals who want to demonstrate a foundational understanding of AI concepts and AWS AI tools,
with a focus on practical business applications of AI: people who are familiar with AI/ML technologies on AWS and use
them, but do not necessarily build AI/ML solutions. Recommended: up to 6 months of exposure to AI/ML technologies on
AWS, and familiarity with core AWS services (Amazon EC2, Amazon S3, AWS Lambda, Amazon Bedrock, Amazon SageMaker AI)
and their use cases, the AWS shared responsibility model, AWS IAM, and AWS pricing models.

**Out of scope for the candidate:** developing or coding AI/ML models or algorithms; data or feature engineering;
hyperparameter tuning or model optimisation; building and deploying AI/ML pipelines or infrastructure; mathematical
or statistical analysis of models; implementing security or compliance protocols for AI/ML systems; developing
governance frameworks and policies.

## Domain 1: Fundamentals of AI and ML (20% of scored content)

1.1 Explain basic AI concepts and terminologies.
- Define basic AI terms (AI, ML, deep learning, neural networks, computer vision, natural language processing [NLP],
  model, algorithm, training and inferencing, bias, fairness, fit, large language model [LLM], generative AI [GenAI],
  agentic AI).
- Describe the similarities and differences between AI, ML, GenAI, deep learning, and agentic AI.
- Describe various types of inferencing (batch, real-time, asynchronous, serverless).
- Describe the different types of data in AI models (labeled and unlabeled, tabular, time-series, image, text,
  structured and unstructured).
- Describe different types of AI/ML learning (supervised learning, unsupervised learning, reinforcement learning).

1.2 Identify practical use cases for AI.
- Recognize applications where AI/ML can provide value (assist human decision making, solution scalability,
  automation).
- Determine when AI/ML solutions are not appropriate (cost-benefit analyses, situations when a specific outcome is
  needed instead of a prediction).
- Select the appropriate AI/ML techniques for specific use cases (regression, classification, clustering).
- Identify examples of real-world AI applications (computer vision, NLP, speech recognition, recommendation systems,
  fraud detection, forecasting, knowledge bases, agentic AI).
- Explain the capabilities of AWS managed AI/ML services (Amazon SageMaker AI, Amazon Transcribe, Amazon Translate,
  Amazon Comprehend, Amazon Lex, Amazon Polly).
- Identify when traditional ML models or foundation models (FMs) are appropriate for a specific use case (regulatory
  concerns, explainability requirements, operational constraints).

1.3 Describe the AI/ML development lifecycle.
- Describe and differentiate components of an AI/ML pipeline.
- Describe sources of FM models (open source pre-trained models, training custom models).
- Describe methods to use a model in production (managed API service, self-hosted API).
- Identify relevant AWS services and features for each stage of an AI/ML pipeline (Amazon Bedrock, Amazon Quick,
  Kiro, SageMaker AI).
- Describe fundamental concepts of ML operations (MLOps) (experimentation, repeatable processes, scalable systems,
  managing technical debt, achieving production readiness, model monitoring, model re-training).
- Describe model performance metrics (accuracy, precision, recall, F1 score) and business metrics (cost per user,
  development costs, customer feedback, return on investment [ROI]) to evaluate ML models.

## Domain 2: Fundamentals of GenAI (24%)

2.1 Explain the basic concepts of generative AI.
- Define foundational GenAI concepts (tokens, chunking, embeddings, vectors, prompt engineering, transformer-based
  LLMs, foundation models, multi-modal models, diffusion models).
- Identify potential use cases for GenAI models (image, video, and audio generation; summarization; AI assistants;
  translation; code generation; customer service agents; search; recommendation engines).
- Describe the FM lifecycle (data selection, model selection, pre-training, fine-tuning, evaluation, deployment,
  feedback).
- Describe the token-based pricing model and its effect on cost and performance for inference.
- Describe the role of context engineering in FM applications.
- Define foundational agentic AI concepts (multi-agent system patterns for complex AI applications, Model Context
  Protocol [MCP] and its role in connecting agents to external systems, multi-agent communication patterns, memory
  management, tool usage, and workflow orchestration).

2.2 Understand the capabilities and limitations of GenAI for solving business problems.
- Describe the advantages of GenAI (adaptability, responsiveness, conversational capabilities, ability to generate
  content).
- Identify disadvantages of GenAI solutions (hallucinations, interpretability, inaccuracy, nondeterminism).
- Identify factors to consider when selecting GenAI models (model types, performance requirements, capabilities,
  constraints, compliance, cost, latency, model complexity).
- Determine business value and metrics for GenAI applications (cross-domain performance, ROI, efficiency, conversion
  rate, average revenue per user, accuracy, customer lifetime value).

2.3 Describe AWS infrastructure and technologies for building GenAI applications.
- Identify AWS services and features to develop GenAI applications (Amazon Bedrock, Amazon SageMaker AI, SageMaker
  JumpStart, Amazon Quick, Kiro, Strands Agents, Amazon Bedrock AgentCore).
- Describe the advantages of using AWS GenAI services to build applications (accessibility, lower barrier to entry,
  efficiency, cost-effectiveness, speed to market, ability to meet business objectives).
- Describe the benefits of AWS infrastructure for GenAI applications (security, compliance, responsibility, safety).
- Describe cost tradeoffs of AWS GenAI services (responsiveness, availability, redundancy, performance, regional
  coverage, token-based pricing, provisioned throughput, custom models).

## Domain 3: Applications of Foundation Models (28%)

3.1 Describe design considerations for applications that use foundation models.
- Identify selection criteria to choose FMs (cost, modality, latency, multi-lingual, model size, model complexity,
  customization, input/output length, prompt caching).
- Describe the effect of inference parameters on model responses (temperature, input/output length).
- Define Retrieval Augmented Generation (RAG) and describe its business applications (Amazon Bedrock Knowledge Bases).
- Identify AWS services that help store embeddings within vector databases (Amazon OpenSearch Service, Amazon Aurora,
  Amazon Neptune, Amazon RDS for PostgreSQL).
- Explain the cost tradeoffs of various approaches to FM customization (pre-training, fine-tuning, in-context
  learning, RAG, model distillation).
- Define the role of AI agents and describe AI agents' business applications.

3.2 Choose effective prompt engineering techniques.
- Define the concepts and constructs of prompt engineering (context, instruction, negative prompts).
- Define techniques for prompt engineering (chain-of-thought, zero-shot, single-shot, few-shot, prompt templates).
- Identify and describe the benefits and best practices for prompt engineering (response quality improvement,
  experimentation, guardrails, discovery, specificity and concision, using multiple comments).
- Define potential risks and limitations of prompt engineering (exposure, poisoning, hijacking, jailbreaking).
- Describe prompt versioning and management strategies that use Amazon Bedrock Prompt Management.

3.3 Describe the training and fine-tuning process for FMs.
- Describe the key elements of training an FM (pre-training, fine-tuning, continuous pre-training, distillation).
- Define methods for fine-tuning an FM (instruction tuning, adapting models for specific domains, transfer learning,
  continuous pre-training).
- Describe how to prepare data to fine-tune an FM (data curation, governance, size, labeling, representativeness,
  reinforcement learning from human feedback [RLHF]).

3.4 Describe methods to evaluate FM performance.
- Determine approaches to evaluate FM performance (human-in-the-loop evaluation, benchmark datasets, Amazon Bedrock
  Model Evaluation).
- Identify relevant metrics to assess FM performance (ROUGE, BLEU, BERTScore, LLM-as-a-judge).
- Determine whether an FM effectively meets business objectives (productivity, user engagement, task engineering).
- Identify approaches to evaluate the performance of applications built with FMs (RAG, agents, workflows).
- Identify business objective alignment metrics for AI applications (task completion rate, user satisfaction, cost
  per interaction).

## Domain 4: Guidelines for Responsible AI (14%)

4.1 Explain the development of AI systems that are responsible.
- Identify features of responsible AI (bias, fairness, inclusivity, robustness, safety, veracity).
- Explain how to use tools to identify features of responsible AI (Amazon Bedrock Guardrails).
- Define responsible practices to select a model (environmental considerations, sustainability).
- Identify legal risks of working with GenAI (intellectual property infringement claims, biased model outputs, loss
  of customer trust, end user risk, hallucinations).
- Identify characteristics of datasets (inclusivity, diversity, curated data sources, balanced datasets).
- Describe effects of bias and variance (effects on demographic groups, inaccuracy, overfitting, underfitting).
- Describe tools to detect and monitor bias, trustworthiness, and truthfulness (analyzing label quality, human
  audits, subgroup analysis).

4.2 Recognize the importance of transparent and explainable models.
- Describe the differences between models that are transparent and explainable and models that are not.
- Describe tools to identify transparent and explainable models (Amazon SageMaker Model Cards, Amazon Bedrock Model
  Evaluations, open source models, data, licensing).
- Identify tradeoffs between model safety and transparency (measure interpretability and performance).
- Describe principles of human-centered design for explainable AI (user-feedback mechanisms, AI decision
  transparency).

## Domain 5: Security, Compliance, and Governance for AI Solutions (14%)

5.1 Explain methods to secure AI systems.
- Identify AWS services and features to secure AI systems (IAM roles, policies, and permissions; encryption; Amazon
  Macie; AWS PrivateLink; AWS shared responsibility model; Amazon Bedrock AgentCore Identity; Policy in AgentCore;
  Amazon Bedrock Guardrails).
- Describe the concept of source citation and documenting data origins (data lineage, data cataloging, Amazon
  SageMaker Model Cards).
- Describe best practices for secure data engineering (assessing data quality, implementing privacy-enhancing
  technologies, data access control, data integrity).
- Describe security and privacy considerations for AI systems (application security, threat detection,
  vulnerability management, infrastructure protection, prompt injection, encryption at rest and in transit, data
  leakage prevention, output filtering and validation, audit trail and logging requirements for AI interactions,
  toxicity).
- Describe hallucination detection methods and grounding techniques to improve output accuracy (RAG grounding,
  output validation, confidence scoring).

5.2 Recognize governance and compliance regulations for AI systems.
- Identify AWS services and features to assist with governance and regulation compliance (AWS Config, Amazon
  Inspector, AWS Artifact, AWS CloudTrail, AWS Trusted Advisor).
- Describe data governance strategies (data lifecycles, logging, residency, monitoring, observation, retention).
- Describe processes to follow governance protocols (policies, review cadence, review strategies, governance
  frameworks such as the Generative AI Security Scoping Matrix, transparency standards, team training requirements).

## In-scope AWS services (the guide: non-exhaustive, subject to change)

- Analytics: AWS Data Exchange, Amazon EMR, AWS Glue, AWS Glue DataBrew, AWS Lake Formation, Amazon OpenSearch
  Service, Amazon Quick, Amazon Redshift
- Cloud Financial Management: AWS Budgets, AWS Cost Explorer
- Compute: Amazon EC2, AWS Lambda
- Containers: Amazon ECS, Amazon EKS
- Database: Amazon Aurora, Amazon DocumentDB (with MongoDB compatibility), Amazon DynamoDB, Amazon ElastiCache,
  Amazon Neptune, Amazon RDS
- Developer Tools: Kiro, Strands Agents
- Machine Learning: Amazon Bedrock, Amazon Bedrock AgentCore, Amazon Comprehend, Amazon Lex, Amazon Nova, Amazon
  Personalize, Amazon Polly, Amazon Rekognition, Amazon SageMaker AI, Amazon SageMaker JumpStart, Amazon Textract,
  Amazon Transcribe, Amazon Translate, AWS Transform
- Management and Governance: AWS CloudTrail, Amazon CloudWatch, AWS Config, AWS Trusted Advisor, AWS Well-Architected
  Tool
- Networking and Content Delivery: Amazon CloudFront, Amazon VPC
- Security, Identity, and Compliance: AWS Artifact, AWS IAM, Amazon Inspector, AWS KMS, Amazon Macie, AWS Secrets
  Manager
- Storage: Amazon S3, Amazon S3 Glacier

## Out of scope (selected, from the guide's list)

AWS CloudShell, AWS X-Ray, Amazon Cognito, Amazon GuardDuty, AWS Security Hub, AWS WAF, AWS Shield, AWS Control Tower,
Amazon Managed Grafana, AWS HealthImaging, AWS HealthOmics, Amazon Route 53, AWS Backup, IoT and media services.
Lessons do not teach these; labs may still use a convenience tool where noted, but the exam won't ask about it.
