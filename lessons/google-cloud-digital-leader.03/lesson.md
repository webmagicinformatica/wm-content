# Final review: digital transformation, data and AI (sections 1 to 3)

The first three sections of the Cloud Digital Leader exam cover digital transformation, data transformation and
artificial intelligence. Together they make up a little over half of the exam. Questions are usually short business
scenarios with four plausible answers. This review gathers the ideas that come up most often, and the distractors that
are built to look right.

## Digital transformation with Google Cloud

- **Cloud benefits**: scalability, cost-effectiveness (pay for use), agility and speed, flexibility, security, global
  reach and high availability, data-driven insights, and the strategic value of focusing on what sets you apart.
- **Drivers** of transformation: customer expectations, competition, new technology such as AI, and cost pressure.
  **Hurdles**: legacy systems, skills gaps, culture and fear of change, and security or compliance concerns. Not adopting
  the cloud carries risks too: falling behind and carrying growing technical debt.
- **Google Cloud differentiators**: world-leading AI, openness and interoperability, AI Hypercomputer, an AI-ready data
  platform, security, and a global private network.
- **Cloud models**: private cloud (dedicated to one organisation), **hybrid** (on-premises plus public cloud) and
  **multicloud** (more than one public provider).
- **Geography**: a **region** is a geographic area; it contains **zones**, which are separate failure domains; **edge
  locations** bring content and network entry points close to users.
- **Service models**: **IaaS** (you manage the operating system and up, such as Compute Engine), **PaaS** (you manage
  the application and data), **SaaS** (you use the finished software).

## Exploring data transformation

- **Database** (transactions, current data), **data warehouse** (structured data for analytics) and **data lake** (raw
  data of any type, stored cheaply).
- **Data types**: structured, semi-structured and unstructured; first-, second- and third-party data.
- **Data supply chain**: genesis, collection, processing, storage, analysis and activation. **Governance** sets who owns
  data, its quality, security and access.

| Need | Product |
|---|---|
| Familiar relational database, managed (MySQL, PostgreSQL, SQL Server) | Cloud SQL |
| High-performance PostgreSQL-compatible database | AlloyDB |
| Relational at global scale with strong consistency | Spanner |
| Huge volumes of fast reads and writes, such as time series or IoT | Bigtable |
| Document database for mobile and web apps | Firestore |
| Serverless data warehouse for analytics | BigQuery |
| Objects such as images, videos and backups | Cloud Storage |

- **Cloud Storage classes**: Standard (frequent access), Nearline, Coldline and Archive (rarer access, lower storage
  price, higher retrieval cost and minimum storage periods); **Autoclass** moves objects automatically.
- **Analytics**: **Looker** gives governed, shared business definitions and dashboards; **Pub/Sub** ingests streams of
  events; **Dataflow** processes streaming and batch data; Managed Service for Apache Spark runs Spark workloads.

## Innovating with Google Cloud AI

- **AI** is the broad field; **machine learning** learns patterns from data; **generative AI** creates new content;
  **agentic AI** plans and acts toward goals using tools, within limits people set.
- ML helps when rules are too complex to write, data is too large to analyse by hand, or decisions must scale.
- **Data quality dimensions**: completeness, uniqueness, timeliness, validity, accuracy and consistency. Poor data
  makes poor models.
- **Responsible and explainable AI**: fairness, privacy, safety, accountability, and being able to explain a decision.
- **Choosing an AI solution**: weigh implementation speed, development effort, differentiation, expertise needed, and
  choice and flexibility.
- **Options**, from least to most effort: pre-trained APIs (Vision, Translation, Speech-to-Text) and Gemini models;
  **AutoML** on Agent Platform with your own data; custom models on **Gemini Enterprise Agent Platform** (formerly Vertex
  AI); **BigQuery ML** builds models with SQL where the data already lives. **AI Hypercomputer** combines GPUs, TPUs,
  software and flexible consumption for AI workloads.

## Common traps

| Trap | Truth |
|---|---|
| BigQuery for an app's transactions | BigQuery is a warehouse for analytics, not a transactional database |
| Archive storage is always cheapest | Colder classes cost less to store but more to read |
| Hybrid and multicloud mean the same | Hybrid includes your own infrastructure; multicloud uses several public clouds |
| Build a custom model for a common task | A pre-trained API is faster and cheaper for common tasks |

## How to read a scenario

1. Find the **business goal** (lower cost, faster launch, global users, insights).
2. Find the **constraint** (little ML expertise, data must stay in a country, existing PostgreSQL skills).
3. Remove answers that ignore either one, then choose the most managed option that meets both.

## Try it

1. Cover the product column in the database table and name each product from its need.
2. For each trap, write a one-line scenario that would tempt you, and the right answer.
3. Take one practice question and underline the goal and the constraint before reading the options.

## Exam tips

- Read for the **business goal and the constraint** first.
- Prefer **managed and pre-built** options unless the scenario needs control or differentiation.
- Know which database fits which need; **BigQuery is analytics**.
- Know the six **data quality dimensions** and the AI options from least to most effort.

## Key terms

- **Region / zone**: a geographic area / an isolated location within it.
- **Data warehouse / data lake**: structured analytics store / raw data store.
- **Data supply chain**: the path from data creation to action.
- **Pre-trained API**: a ready-made model for a common task.
- **BigQuery ML**: machine learning in BigQuery using SQL.
