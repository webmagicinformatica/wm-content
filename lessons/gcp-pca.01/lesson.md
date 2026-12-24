# The Google Cloud Well-Architected Framework: six pillars and how architects use them

A team shows you a new design. It runs on managed services, it scales, and the demo went well. Then someone asks: what happens when a zone fails? Who gets paged? How much will it cost at ten times the traffic? Is customer data encrypted with keys the company controls? A good design answers all of these, not only the ones the team thought about first. The **Google Cloud Well-Architected Framework** gives you the full list of questions to ask.

Think of it as a building inspection. One inspector checks the wiring, another the plumbing, another the fire exits. The building passes only when every inspector signs. The framework's six pillars are the six inspectors for a cloud workload.

## What the framework is

The Well-Architected Framework is Google Cloud's guidance for designing, building and operating workloads that are reliable, secure, efficient and cost-effective. It replaced the older Google Cloud Architecture Framework and is organised into **six pillars**, each with a short set of principles and many detailed recommendations. It also has **perspectives** that apply the pillars to particular areas, such as AI and machine learning, and to particular industries.

You don't follow it like a checklist from top to bottom. You use it to review a design from six angles, to find gaps, and to make trade-offs on purpose rather than by accident.

## The six pillars

| Pillar | The question it asks | Core principles (summarised) |
|---|---|---|
| **Operational excellence** | Can we run this well, every day? | Operational readiness, incident and problem management, resource management, automating and managing change, continuous improvement |
| **Security, privacy and compliance** | Is it protected, and can we prove it? | Security by design, zero trust, shift-left security, preemptive cyber defence, AI used safely and for security, meeting regulation and privacy needs |
| **Reliability** | Does it keep working for users when things fail? | Goals based on user experience (SLOs), redundancy, horizontal scale, observability, graceful degradation, testing recovery, blameless postmortems |
| **Cost optimization** | Does the spending match the value? | Align spending with business value, a cost-aware culture, optimise resource usage, optimise continuously |
| **Performance optimization** | Is it fast and efficient at any load? | Plan resource allocation, use elasticity, design modular systems, monitor and improve performance continuously |
| **Sustainability** | Does it use energy and resources responsibly? | Choose low-carbon regions, use resources efficiently, measure the footprint (the Carbon Footprint report), develop energy-efficient software |

The exact wording of each principle changes as Google updates the framework, so read the current pillar pages before an exam or a design review.

## How architects use it

1. **Requirements first.** Each pillar turns into requirements: an availability target (reliability), a cost per customer (cost), a regulation to meet (security and compliance), a latency target (performance).
2. **Design review.** Walk the design through each pillar and write down what is covered, what is missing and why.
3. **Trade-offs.** Pillars pull against each other. A second region raises reliability and cost. Strict encryption controls add operational work. The framework doesn't decide for you; it makes the trade-off visible so the business can choose.
4. **Continuous review.** Workloads change. Review again after a major release, a new regulation or a change in traffic.

## Worked example: reviewing an online booking service

A booking service runs on a regional Cloud Run service with a Cloud SQL database in one zone.

- **Reliability:** Cloud Run is regional, but the database is a single zone. Recommendation: enable Cloud SQL high availability and define an SLO for successful bookings.
- **Security:** the service account has the Editor role. Recommendation: grant only the roles it needs and keep database credentials in Secret Manager.
- **Cost:** minimum instances are set to 10 all night. Recommendation: lower them outside business hours.
- **Performance:** search queries are slow at peak. Recommendation: add an index and cache popular searches in Memorystore.
- **Operational excellence:** there are no alerts. Recommendation: alert on the SLO burn rate, not on CPU.
- **Sustainability:** the region was chosen by habit. Recommendation: compare low-carbon regions that meet the latency and residency needs.

Notice the trade-off: high availability for the database adds cost. Writing it down lets the business accept that cost for the reliability it buys.

## Try it

1. Open the Well-Architected Framework in the Google Cloud documentation (search for "Google Cloud Well-Architected Framework").
2. Open the reliability pillar and read its list of core principles.
3. Pick a small system you know and write one sentence per pillar: what is good and what is missing.
4. Write down one trade-off between two pillars.
5. Nothing to clean up: you only read and took notes.

## Exam tips

- Expect the pillars to be woven into scenarios rather than named. A question about paging the right people is operational excellence; one about a carbon target is sustainability.
- When two answers both work, prefer the one that meets the stated requirement with less operational effort: managed services usually win.
- Reliability answers start from user-facing goals (SLOs), not from server metrics.
- Watch for trade-offs in the case studies: "reliability and cost management are our top priorities" means the answer must respect both.

## Key terms

- **Pillar:** one of the six areas of the framework, each with principles and recommendations.
- **Perspective:** the pillars applied to a specific area, such as AI and ML, or an industry.
- **Trade-off:** a choice where improving one quality costs another.
- **Design review:** walking a design through the pillars to find gaps before they become incidents.
