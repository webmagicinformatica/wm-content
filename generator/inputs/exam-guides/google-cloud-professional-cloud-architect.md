# Professional Cloud Architect: certification exam guide

Source: Google Cloud, "Professional Cloud Architect Certification exam guide" (English PDF,
services.google.com/fh/files/misc/professional_cloud_architect_exam_guide_english.pdf), the renewal exam guide
(services.google.com/fh/files/misc/professional_cloud_architect_renewal_exam_guide_eng.pdf), the renewal overview and
FAQ (services.google.com/fh/files/misc/pca_renewal_exam_overview_and_faqs.pdf), the four v6.1 case studies
(services.google.com/fh/files/misc/v6.1_pca_<name>_case_study_english.pdf) and the certification page
cloud.google.com/learn/certification/cloud-architect. Read on 24 Dec 2026. The section titles, weights and
considerations below are transcribed from the standard guide. The exam facts come from the certification page and
change, so lessons must tell learners to check them there.

**Exam facts (certification page, 24 Dec 2026):** standard exam: 2 hours; 50 to 60 multiple-choice and
multiple-select questions; US$200 plus tax where applicable; English and Japanese; online-proctored or
onsite-proctored; valid for 2 years; no prerequisites; recommended experience 3+ years in industry including 1+ year
designing and managing solutions on Google Cloud. Google publishes no pass mark. Each exam includes **2 of the 4 case
studies**; case-study questions are **20-30%** of the exam, and the case study can be shown on a split screen.
**Renewal exam:** 1 hour, 25 questions, US$100, English and Japanese, 1 case study aligned to generative AI (Cymbal
Retail or Altostrat Media) making up 90-100% of the exam; open from 60 days before to 30 days after expiry; four
sections weighted ~30/40/20/10 (design; managing and provisioning; security and compliance; managing implementation).

**Who it is for:** a Professional Cloud Architect leverages Google Cloud technologies to design, develop and manage
robust, secure, scalable, efficient, cost-effective, highly available and flexible solutions that drive business
objectives: enterprise cloud strategy, solution design, workload migration approaches, deployment and orchestration,
optimisation and architectural best practices, across legacy, multicloud or hybrid environments.

**The Well-Architected Framework is a key requirement.** Its six pillars (operational excellence, security,
reliability, performance optimization, cost optimization and sustainability) are "implicitly and explicitly woven
throughout the exam objectives".

**What is new in this guide (v6.1):** six sections weighted 25/17.5/17.5/15/12.5/12.5; the Well-Architected Framework
named as a key requirement and the operational excellence pillar as its own objective (6.1); Gemini Cloud Assist (1.2,
5.1); AI and ML design (Gemini models, Agent Builder, Model Garden, AI Hypercomputer), end-to-end ML on Gemini
Enterprise Agent Platform (Agent Platform Pipelines, data integration, GPUs and TPUs) and prebuilt AI APIs and Gemini
Enterprise features (AI agents and NotebookLM, now named Gemini Notebook) (2.4, 2.5); securing AI (Model Armor,
Sensitive Data Protection, secure model deployment), Chrome Enterprise Premium and the software supply chain (3.1);
Google Cloud Migration Center (1.4); Private Service Connect and Google Cloud VMware Engine networking; reliability
testing such as chaos engineering (6.6). The four case studies are Altostrat Media, Cymbal Retail, EHR Healthcare and
KnightMotives Automotive; three of them centre on generative AI.

**Names:** the guide uses "Agent Builder" and "NotebookLM"; the Dec 2026 product names are Gemini Enterprise Agent
Platform (Agent Studio, Agent Search) and Gemini Notebook. Lessons use the current names and mention the guide's.

## Section 1: Designing and planning a cloud solution architecture (~25% of the exam)

**1.1 Designing a cloud solution infrastructure that meets business requirements. Considerations include:**
- Business use cases and product strategy
- Identifying functional and non-functional requirements
- Business continuity plan
- Cost optimization
- Supporting the application design
- Integration patterns with external systems
- Movement of data
- Design decision trade-offs
- Workload disposition strategies (e.g., build, buy, modify, or deprecate)
- Success measurements (e.g., key performance indicators [KPI], return on investment [ROI], and metrics)
- Security and compliance
- Observability

**1.2 Designing a cloud solution infrastructure that meets technical requirements. Considerations include:**
- Familiarity with the Google Cloud Well-Architected Framework
- High availability and fail-over design
- Flexibility of cloud resources
- Scalability to meet growth requirements
- Performance and latency
- Gemini Cloud Assist
- Backup and recovery

**1.3 Designing network, storage, and compute resources. Considerations include:**
- Integration with on-premises/multicloud environments
- Google Cloud AI and machine learning solutions (e.g., Gemini LLMs, Agent Builder, Model Garden, Gemini models, and AI Hypercomputer)
- Cloud-native networking (e.g., virtual private cloud [VPC], peering, firewalls, load balancers, routing, container networking, shared VPC, and Private Service Connect)
- Choosing data processing solutions
- Choosing appropriate storage types (e.g., object, file, and databases)
- Mapping compute needs to platform products (e.g., Google Kubernetes Engine [GKE], Cloud Run, and Cloud Run functions)
- Choosing compute resources (e.g., spot VMs, custom machine types, and specialized workload)

**1.4 Creating a migration plan (i.e., documents and architectural diagrams). Considerations include:**
- Integrating solutions with existing systems
- Assessing and migrating systems and data to support the solution (e.g., Google Cloud Migration Center)
- Using migration methodologies, workload testing, network planning, and dependency planning
- Determining software license implications and financial impact

**1.5 Envisioning future solution improvements. Considerations include:**
- Cloud and technology improvements
- Evolution of business needs
- Cloud-first design approach

## Section 2: Managing and provisioning a cloud solution infrastructure (~17.5% of the exam)

**2.1 Configuring network topologies. Considerations include:**
- Extending to on-premises environments (hybrid networking)
- Extending to a multicloud environment that may include Google Cloud-to-Google Cloud communication
- Security protection (e.g. intrusion protection, access control, and firewalls)
- VPC design and load balancing (e.g., access to cloud, internet, and cloud adjacent services)

**2.2 Configuring individual storage systems. Considerations include:**
- Data storage allocation
- Data processing and compute provisioning
- Security and access management
- Configuration for data transfer and latency
- Data retention and data lifecycle management
- Data growth planning
- Data protection (e.g., backup and recovery)

**2.3 Configuring compute systems. Considerations include:**
- Compute resource provisioning
- Compute volatility configuration (spot vs. standard)
- Cloud-native network configuration for compute resources (e.g., Compute Engine, GKE, serverless networking, and Google Cloud VMware Engine)
- Infrastructure orchestration, resource configuration, and patch management
- Container orchestration
- Serverless computing

**2.4 Leveraging Gemini Enterprise Agent Platform for end-to-end ML workflows. Considerations include:**
- Using Agent Platform Pipelines to automate and orchestrate the ML lifecycle
- Preparing for Agent Platform data integration
- Using AI Hypercomputer (e.g., using AI Hypercomputer, Cloud Run functions, and Agent Platform for ML/AI workloads; integrating GPUs and TPUs in ML model training and serving; optimizing for different consumption models; and running large-scale AI model trainings)

**2.5 Configuring prebuilt solutions or APIs with Agent Platform. Considerations include:**
- Differentiating between the Google AI APIs (e.g., Search, Conversation, Vision, Image, Video, and Audio)
- Integrating Gemini Enterprise features (AI Agents and NotebookLM) to enhance workflows
- Integrating AI models from Model Garden into the solution

## Section 3: Designing for security and compliance (~17.5% of the exam)

**3.1 Designing for security. Considerations include:**
- Identity and Access Management (IAM)
- Resource hierarchy (organizations, folders, and projects)
- Data security (key management, encryption, secret management)
- Separation of duties
- Security controls (e.g., auditing, VPC Service Controls, context aware access, organization policy, and hierarchical firewall policy)
- Managing customer-managed encryption keys with Cloud Key Management Service (Cloud KMS)
- Secure remote access (e.g., Identity-Aware Proxy, service account impersonation, Chrome Enterprise Premium, and Workload Identity Federation)
- Securing software supply chain
- Securing AI (e.g., Model Armor, Sensitive Data Protection, and secure model deployment)

**3.2 Designing for compliance. Considerations include:**
- Legislation and regulation (e.g., health record privacy, children’s privacy, data privacy, ownership, and data sovereignty)
- Commercial (e.g., sensitive data such as credit card information handling and personally identifiable information [PII])
- Industry certifications (e.g., SOC 2)
- Audits (including logs)

## Section 4: Analyzing and optimizing technical and business processes (~15% of the exam)

**4.1 Analyzing and defining technical processes. Considerations include:**
- Software development lifecycle (SDLC)
- Continuous integration/continuous deployment
- Troubleshooting/root cause analysis best practices
- Testing and validation of software and infrastructure
- Service catalog and provisioning
- Disaster recovery

**4.2 Analyzing and defining business processes. Considerations include:**
- Stakeholder management (e.g., influencing and facilitation)
- Change management
- Team assessment/skills readiness
- Decision-making processes
- Customer success management
- Cost optimization/resource optimization (CapEx/OpEx)
- Business continuity

## Section 5: Managing implementation (~12.5% of the exam)

**5.1 Advising development and operation teams to ensure the successful deployment of the solution. Considerations include:**
- Application and infrastructure deployment
- API management best practices (e.g., Apigee)
- Testing frameworks (load/unit/integration)
- Data and system migration and management tooling
- Gemini Cloud Assist

**5.2 Interacting with Google Cloud programmatically. Considerations include:**
- Cloud Shell Editor, Cloud Code, and Cloud Shell Terminal
- Google Cloud SDKs (e.g., gcloud, gsutil, and bq)
- Cloud Emulators (e.g., Bigtable, Spanner, Pub/Sub, and Firestore)
- Infrastructure as Code (e.g., IaC and Terraform)
- Accessing Google API best practices
- Google API client libraries

## Section 6: Ensuring solution and operations excellence (~12.5% of the exam)

**6.1 Understanding the principles and recommendations of the operational excellence pillar of the Google Cloud Well-Architected Framework**

**6.2 Familiarity with Google Cloud Observability solutions. Considerations include:**
- Monitoring and logging
- Profiling and benchmarking
- Alerting strategies

**6.3 Deployment and release management**

**6.4 Assisting with the support of deployed solutions**

**6.5 Evaluating quality control measures**

**6.6 Ensuring the reliability of solutions in production (e.g., chaos engineering, penetration testing, and load testing)**

## The four case studies (v6.1, transcribed)

### Altostrat Media

**Company Overview**

Altostrat is a prominent player in the media industry, with an extensive collection of audio and video content that comprises podcasts, interviews, news broadcasts, and documentaries. Their success in delivering premium content to a diverse audience requires a content management system that can keep pace with the dynamic media landscape.

**Solution Concept**

Altostrat seeks to modernize its content management and user engagement strategies using Google Cloud's generative AI. They want a platform that empowers customers with personalized recommendations, natural language interactions, and seamless self-service support. Simultaneously, they want to drive revenue growth through dynamic pricing, targeted marketing, and personalized product suggestions. The seamless integration of AI-powered tools into their existing Google Cloud environment will enable Altostrat to efficiently manage their vast media library, enhance user experiences, and unlock new revenue streams. Google Cloud’s generative AI will solidify their leadership in the media industry.

**Existing Technical Environment**

Altostrat's content management and delivery platform leverages GKE for scalability and high availability, essential for handling their vast media library. Their extensive media library, spanning various documents, audio and video formats, is stored in Cloud Storage. To gain valuable insights into user behavior, content consumption patterns, and audience demographics, Altostrat leverages BigQuery as their primary data warehouse. Additionally, they use Cloud Run functions for serverless execution of event-driven tasks such as video transcoding, metadata extraction, and personalized content recommendations. While Altostrat has made significant strides in cloud adoption, they also maintain some legacy on-premises systems for specific workflows like content ingestion and archival. These systems are slated for modernization and migration to Google Cloud in the near future. User management and authentication are currently handled through a combination of Google Identity and third-party identity providers. For monitoring and observability, Altostrat relies on a mix of native Google Cloud tools like Cloud Monitoring and open-source solutions like Prometheus, with alerts primarily delivered via email notifications.

**Business Requirements**

- Accelerate and enhance the reliability of operational workflows across all environments. [Google Cloud + On-premises]
- Simplify infrastructure management for rapid application deployment.
- Optimize cloud storage costs while maintaining high availability and scalability for media content.
- Enable natural language interaction with the platform with 24/7 user support.
- Automatically generate concise summaries of media content.
- Extract rich metadata from media assets using NLP and computer vision.
- Detect and filter inappropriate content.
- Analyze media content to identify trends and extract insights.
- Inform content strategy and decision-making with data.

**Technical Requirements**

- Modernize CI/CD for containerized deployments with a centralized management platform.
- Secure, high-performance hybrid cloud connectivity for data ingestion.
- Provide scalable, performant kubernetes environments both on-premises and in the cloud.
- Optimize cloud storage costs for growing media volumes.
- Design AI-powered detection of harmful content.
- Ensure that AI systems are auditable and their decisions can be explained
- Leverage LLMs and conversational AI for personalized experiences and content virality.
- Develop advanced chatbots with natural language understanding to provide personalized assistance.
- Automated summarization for diverse media.

**Executive Statement**

At Altostrat, we are embracing the next frontier of artificial intelligence to revolutionize our content strategy. By harnessing the power of generative AI, we will create an unparalleled user experience by empowering our audience with intelligent tools for content discovery, personalized recommendations, and seamless interaction. Reliability and cost management are our top priorities. This strategic initiative will deepen engagement, foster customer loyalty, and unlock new revenue streams through targeted marketing and tailored content offerings. We see a future where AI-driven innovation is central to our business, leading to greater success for our company and delivering exceptional value to our customers.

### Cymbal Retail

**Company Overview**

Cymbal is an online retailer experiencing significant growth. The retailer specializes in a large assortment of products spanning several retail sub-verticals, which makes managing their extensive product catalog a constant challenge.

**Solution Concept**

Cymbal wants to modernize its operations and enhance the customer experience in three core areas:
- Catalog and Content Enrichment: Cymbal wants to automate and improve the accuracy of their product catalog by utilizing gen AI to generate product attributes, descriptions, and images from supplier-provided information. This solution will streamline their catalog management, reduce manual effort and errors, and ensure information is consistent across all their sales channels.
- Conversational Commerce with Product Discovery: To enhance customer engagement and drive sales conversion, Cymbal wants to implement a Conversational Commerce solution. This solution will involve integrating AI-powered virtual agents into their website and mobile app to provide customers with a personalized and intuitive shopping experience through natural language conversations. These agents will utilize Google Cloud's Discovery AI to process user requests and retrieve the most relevant products based on each customer's needs and preferences, creating a more engaging and satisfying shopping journey.
- Technical Stack Modernization: To streamline operations and reduce costs around manual processes, data transfer, error handling and remediation, Cymbal wants to modernize their technical stack with cloud-based infrastructure, secure and efficient data handling, 3rd party integrations, and proactive monitoring and security.

**Existing Technical Environment**

Cymbal currently relies on the following environment:
- A mix of on-premises and cloud-based systems.
- A variety of databases, including MySQL, Microsoft SQL Server, Redis, and MongoDB, to store and manage its vast product catalog and customer data.
- Kubernetes clusters to run containerized applications.
- Legacy file-based integrations with on-premises systems, including SFTP file transfers, ETL batch processing.
- A custom-built web application which allows customers to browse the product catalog by querying the relational databases for names and categories of products.
- An IVR (Interactive Voice Response) system to handle initial customer calls and route them to the appropriate departments or agents.
- Call center agents who receive transferred calls from the IVR system and manually enter orders into the system when a customer can’t complete a transaction on their own.
- Various open source tools for monitoring such as Grafana, Nagios, and Elastic. The current technical environment has encountered significant challenges: manual processes are time-consuming and error-prone, data silos limit a unified view of the customer journey, and integrating new technologies is difficult.

**Business Requirements**

Cymbal has outlined these key business requirements for the gen AI solution:
- Automate Product Catalog Enrichment: Reduce manual effort, minimize errors, and ensure accuracy and consistency across the product catalog.
- Improve Product Discoverability: Enhance search relevance and enable customers to find products more efficiently.
- Increase Customer Engagement: Create a more interactive and personalized shopping experience to improve customer satisfaction and potentially reduce product returns.
- Drive Sales Conversion: Provide a more intuitive and helpful shopping experience to improve sales conversion rates and drive revenue growth.
- Reduce costs: Reduce call center staffing costs and data-center hosting costs.

**Technical Requirements**

- Attribute Generation: Accurately derive relevant product attributes from various supplier data, including titles, descriptions, and images, ensuring the attributes align with the product category and Cymbal's existing catalog structure.
- Image Generation and Enhancement: Generate different product image variations from a base image (e.g., showcasing various colors). It should also support background changes, product color adjustments, and the addition of text overlays.
- Automate Product Discovery: Process customer requests expressed in natural language and return highly relevant product results.
- Scalability and Performance: The solution must handle Cymbal's extensive product catalog and accommodate their anticipated growth without compromising performance or user experience.
- Human-in-the-Loop (HITL) Review: Provide a user interface (UI) for associates to review and manage gen AI-generated content, allowing them to approve, reject, or modify suggestions before updating the product catalog.
- Data Security and Compliance: Ensure all customer data, including product information and interactions with virtual agents, are handled securely and comply with relevant industry regulations.

**Executive Statement**

By implementing Google Cloud's Generative AI for Digital Commerce solutions, Cymbal can transform its online retail operations to improve efficiency, enhance customer experience, and drive revenue growth. Key benefits for Cymbal include:
- Reduced operational costs through automation of catalog management tasks.
- Increased efficiency and speed in onboarding new products and updating existing ones.
- Improved accuracy and consistency of product information across all sales channels.
- A more engaging and personalized shopping experience that caters to modern customer preferences for conversational commerce.
- Enhanced product discoverability leading to higher conversion rates and increased sales. This strategic investment in generative AI will position Cymbal to remain competitive and thrive in the rapidly evolving landscape of online retail.

### EHR Healthcare

**Company Overview**

EHR Healthcare is a leading provider of electronic health record software to the medical industry. EHR Healthcare provides their software as a service to multi-national medical offices, hospitals, and insurance providers.

**Solution Concept**

Due to rapid changes in the healthcare and insurance industry, EHR Healthcare’s business has been growing exponentially year over year. They need to be able to scale their environment, adapt their disaster recovery plan, and roll out new continuous deployment capabilities to update their software at a fast pace. Google Cloud has been chosen to replace their current colocation facilities.

**Existing Technical Environment**

EHR’s software is currently hosted in multiple colocation facilities. The lease on one of the data centers is about to expire. Customer-facing applications are web-based, and many have recently been containerized to run on a group of Kubernetes clusters. Data is stored in a mixture of relational and NoSQL databases (MySQL, MS SQL Server, Redis, and MongoDB). EHR is hosting several legacy file- and API-based integrations with insurance providers on-premises. These systems are scheduled to be replaced over the next several years. There is no plan to upgrade or move these systems at the current time. Users are managed via Microsoft Active Directory. Monitoring is currently being done via various open source tools. Alerts are sent via email and are often ignored.

**Business Requirements**

- On-board new insurance providers as quickly as possible.
- Provide a minimum 99.9% availability for all customer-facing systems.
- Provide centralized visibility and proactive action on system performance and usage.
- Increase ability to provide insights into healthcare trends.
- Reduce latency to all customers.
- Maintain regulatory compliance.
- Decrease infrastructure administration costs.
- Make predictions and generate reports on industry trends based on provider data.

**Technical Requirements**

- Maintain legacy interfaces to insurance providers with connectivity to both on-premises systems and cloud providers.
- Provide a consistent way to manage customer-facing applications that are container-based.
- Provide a secure and high-performance connection between on-premises systems and Google Cloud.
- Provide consistent logging, log retention, monitoring, and alerting capabilities.
- Maintain and manage multiple container-based environments.
- Dynamically scale and provision new environments.
- Create interfaces to ingest and process data from new providers.

**Executive Statement**

Our on-premises strategy has worked for years but has required a major investment of time and money in training our team on distinctly different systems, managing similar but separate environments, and responding to outages. Many of these outages have been a result of misconfigured systems, inadequate capacity to manage spikes in traffic, and inconsistent monitoring practices. We want to use Google Cloud to leverage a scalable, resilient platform that can span multiple environments seamlessly and provide a consistent and stable user experience that positions us for future growth.

### KnightMotives Automotive

**Company Overview**

KnightMotives is a car manufacturer specializing in autonomous, self-driving vehicles, including Battery Electric Vehicles (BEVs), hybrids, and traditional internal combustion engine (ICE) vehicles. While KnightMotives has made strides with the in-vehicle experience in their BEV fleet, the hybrid and ICE vehicles have yet to implement these new systems and are viewed poorly by critics and drivers. The lack of modern in-vehicle technology in hybrid and ICE vehicles has resulted in declining sales and customer satisfaction. KnightMotives wants to modernize the consumer experience across all vehicles within five years. Artificial Intelligence offers a unique opportunity to revolutionize the in-vehicle experience, as well as the shopping, buying, and service/maintenance experience. Investment in this new technology will require a shift in financial priorities on a global scale. KnightMotives also wants to improve their online ordering system, which is unreliable. Systems for customers to build their vehicle online for acquisition through a dealer are not delivering the data or reliability that dealers need, causing a strain in the relationship between KnightMotives and dealers. Service technicians and sales staff need better tooling to enhance dealer successes, including built-to-order vehicles.

**Solution Concept**

KnightMotives wants to shift from manufacturing cars to creating a complete and compelling "automotive experience." Their strategy prioritizes delivering a consistent experience across all models, developing AI-powered features, generating new revenue from data monetization, adopting a digital focus to differentiate their brand from competitors, and developing better tools for mechanics and salespeople.

**Existing Technical Environment**

KnightMotives's IT is largely on-premises with some applications on major cloud platforms. Their supply chain runs on an outdated mainframe, and Enterprise Resource Planning (ERP) is also outdated, making new promotions and dealer discounts difficult to implement. Dealers have no budget for new equipment. There is fragmentation across vehicles with multiple code bases, and significant technical debt from supporting backwards compatibility. Network connectivity to manufacturing plants and vehicle connectivity in rural areas are challenges.

**Business Requirements**

Key business requirements include fostering a personalized relationship with the driver and delivering a cohesive experience across all models. Creating a better build-to-order model will reduce time on the lot and provide transparency for both dealers and customers. Additionally, KnightMotives seeks to monetize corporate data to finance new technology investments, as their current AI infrastructure is obsolete and corporate data remains siloed. Security is a paramount concern due to past data breaches. Adherence to European Union (EU) data protection regulations, especially for emerging autonomous platforms, is critical. KnightMotives plans to make significant investments in fully autonomous driving capabilities, with initial implementation targeting regions with favorable regulatory environments. Prioritizing employee upskilling, attracting top-tier talent, and fostering better communication between business and technical teams are also critical objectives.

**Technical Requirements**

- Modernizing the in-vehicle experience includes developing a consistent user experience (UX) that seamlessly integrates AI-powered features across all models, updating in-vehicle hardware and software in legacy models to support new UX features and AI capabilities, and ensuring reliable network connectivity, especially in rural areas, to support real-time AI features and data transmission.
- Network upgrades are necessary to support increased data traffic and improve connectivity between plants and headquarters.
- IT infrastructure modernization requires adopting a hybrid cloud strategy to leverage the benefits of both on-premises and cloud infrastructure, and gradually modernizing or replacing legacy systems to improve efficiency and agility.
- Autonomous vehicle development and testing requires investing in cutting-edge AI and machine learning technologies, building a robust simulation environment, and ensuring compliance with evolving regulations related to autonomous vehicles.
- Data monetization and insights requires implementing a robust data management platform, strict data security and privacy measures, and a scalable AI/ML infrastructure.
- Increased focus on security and risk management involves implementing a comprehensive security framework to protect against cyber threats and data breaches, developing an incident response plan, and providing security awareness training to employees.
- Providing a delightful experience for dealers and customers requires improving the online build-to-order system; developing modern dealer tools to streamline dealer operations, including sales, service, and inventory management; and implementing a comprehensive Customer Relationship Management (CRM) system to track customer interactions, personalize experiences, and improve customer satisfaction.

**Executive Statement**

KnightMotives is committed to enhancing safety and saving lives by leveraging an extensive body of data—encompassing driving, road conditions, behavioral studies, and crash safety statistics—to create compelling digital experiences for drivers. Our AI consistently outperforms national safety statistics, ensuring the unique and coveted KnightMotives experience is aligned across all our vehicle models. Michael Knight, KnightMotives CEO
