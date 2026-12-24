# Design trade-offs, workload disposition and future-proofing

A company has forty applications in its data centre. Some are core to the business, some are ten years old, and one is a spreadsheet macro that runs payroll. Moving all forty to the cloud the same way would waste money and time. An architect decides, application by application, what to build, what to buy, what to change and what to switch off, and explains the trade-offs behind each choice.

## Every design is a set of trade-offs

There is rarely one right answer. Common trade-offs:

| Trade-off | One side | The other side |
|---|---|---|
| Cost vs availability | One zone, cheaper | Several zones or regions, more resilient, more expensive |
| Consistency vs latency | Strong consistency everywhere | Faster reads close to users, with some data slightly behind |
| Managed service vs control | Less to operate, fewer knobs | Full control, more to patch and run |
| Speed of delivery vs customisation | Buy or use a template now | Build exactly what you want, later |
| Security controls vs simplicity | Customer-managed keys, perimeters | Defaults that are easier to run |

A good architect names the trade-off in one sentence ("we accept higher cost for a second region because the business needs 99.99% availability") and records it.

## Workload disposition: build, buy, modify or deprecate

**Workload disposition** means deciding what happens to each workload.

- **Build:** write a new, cloud-native solution. Worth it when the workload sets the business apart and no product does it well.
- **Buy:** use software as a service (SaaS) or a product from Cloud Marketplace. Good for common needs such as email, CRM or ticketing.
- **Modify:** change an existing workload so it runs well in the cloud, from small changes (moving to managed databases) to deeper refactoring (splitting into services, moving to containers).
- **Deprecate:** retire it. Some systems are no longer needed, or their function already exists elsewhere.

These map onto the migration "R" terms you may know: rehost and replatform are light forms of modify, refactor is deep modification, repurchase is buy, and retire is deprecate. Retain (leave it where it is for now) is also a valid choice, for example for systems the business plans to replace soon.

## Deciding with criteria

Score each workload against the same questions:

- **Business value and differentiation:** does it make the business different from competitors?
- **Skills:** can the team build and run the target design?
- **Time:** is there a deadline, such as a data-centre lease ending?
- **Cost:** licences, run cost and the cost of the change itself.
- **Risk:** compliance, data sensitivity and how much can go wrong during the move.

A workload that is low value and costly to keep is a strong candidate to deprecate. A workload that is high value and differentiating is a candidate to build or modify. A commodity need is usually bought.

## Record decisions

Use short **architecture decision records**: the context, the options considered, the decision, and the consequences, including the trade-off accepted. They help the next architect understand why things are the way they are, and they make reviews faster.

## Future-proofing: designing for change

The business will change, and so will the cloud. Designs last longer when they:

- **Default to managed and serverless services**, so improvements arrive without your effort.
- **Use APIs and loose coupling**, so one part can be replaced without rewriting the rest.
- **Keep data portable and well described**, so new analytics and AI services can use it.
- **Are cloud-first**: new features are designed for the cloud from the start, not added to old systems.
- **Are reviewed on a schedule**, to catch product retirements, new regions, new AI services and changes in business needs.

## Worked example: a manufacturer's legacy estate

A car maker runs its supply chain on an old mainframe and its dealer promotions on an outdated ERP system. Dealers complain that discounts take weeks to change.

- **Dealer-facing web apps:** build new, cloud-native apps on managed services, because the dealer experience sets the brand apart.
- **ERP:** buy a modern SaaS ERP rather than modify the old one, because ERP is a common need.
- **Mainframe supply chain:** modify in stages. First expose its data through APIs, then move functions out over time.
- **An old reporting tool nobody uses:** deprecate.

The trade-off: buying the ERP is faster but limits customisation. The decision record says the business accepts that.

## Try it

1. List five applications from a company you know.
2. For each, write build, buy, modify or deprecate, and one sentence explaining why.
3. Write one architecture decision record for the hardest choice, naming the trade-off.
4. Nothing to clean up: this is a planning exercise.

## Exam tips

- When a case study says a system "will be replaced over the next several years" with "no plan to upgrade or move", don't migrate it: keep it and connect to it.
- Commodity needs usually mean buy; differentiating needs mean build or modify.
- Answers that move everything at once, or rebuild everything from scratch, are usually wrong when time or skills are limited.
- Prefer designs that keep options open: APIs, managed services and portable data.

## Key terms

- **Trade-off:** improving one quality at the cost of another.
- **Workload disposition:** the decision to build, buy, modify or deprecate a workload.
- **Architecture decision record:** a short document of a decision, its options and its consequences.
- **Cloud-first:** designing new work for the cloud by default.
