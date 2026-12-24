# APIs as a business: public APIs, monetisation and Apigee

A logistics company has thirty years of shipment data in an old system. Its customers keep phoning to ask where their
parcels are, and online shops want to show delivery estimates on their own checkout pages. Rewriting the old system
would take years. Instead, the company offers a small set of well-defined requests that other software can make: "where
is this parcel?" and "what will this delivery cost?". Those requests are an API, and they turn old data into a product.

## What an API is

An **application programming interface (API)** is a defined way for one piece of software to ask another for data or
an action. The API says which requests you can make, what to send and what you get back.

Think of a restaurant menu. You order from the menu, and the food arrives. You don't walk into the kitchen, and you
don't need to know how the dish is cooked. The kitchen can change its equipment or its staff, and as long as the menu
stays the same, your order still works. An API is the menu; the system behind it is the kitchen.

## APIs help you modernise without rewriting

Many organisations have valuable data and logic locked inside older systems. Putting an API in front of such a system
lets new mobile apps, websites, partners and AI agents use it, while the system behind it is replaced gradually. Teams
build new features against the API instead of against the old system's internals.

## Public APIs create new business

When an organisation opens APIs to partners or the public, others can build on its platform:

- **Partners** add your service to their products (an online shop shows your delivery estimates).
- **New channels** open without you building every app yourself.
- **Monetisation**: you can charge per call or by plan, with a free tier for developers to try it.

Payments, maps and weather data are familiar examples of services that many businesses consume through APIs.

## API management

Once many consumers depend on your APIs, you need to manage them. **API management** covers:

| Need | What it provides |
|---|---|
| Security | API keys, OAuth tokens and protection against threats and abuse |
| Rate limits and quotas | Fair use, and protection for the systems behind the API |
| Analytics | Who calls which API, how often, how fast and with which errors |
| Developer portal | Documentation and self-service sign-up for developers |
| Monetisation | Plans, usage tracking and billing for paid APIs |

## Apigee

**Apigee** is Google Cloud's API management platform. It helps you design, secure, publish, monitor and monetise APIs.
Requests from apps, partners and AI agents pass through Apigee, which checks keys and tokens, applies rate limits,
records analytics and then forwards the request to the system behind it. Apigee can manage APIs whose back ends run on
Google Cloud, on premises or on other clouds, and it can manage the APIs that AI agents call as tools.

## Treat APIs as products

Successful API programmes treat each API as a **product**: it has an owner, clear documentation, versions that change
carefully so existing consumers don't break, and measures of success such as active developers or revenue.

## A worked example

The logistics company publishes two APIs through Apigee: parcel tracking and delivery quotes. Partners sign up in the
developer portal and get keys. Online shops call the quote API at checkout; a mobile app and a customer-service AI agent
call the tracking API. Apigee enforces a free plan with a monthly limit and paid plans above it. Its dashboard shows
calls, errors and revenue by partner. Phone calls about parcels fall, and the API becomes a new revenue line.

## Try it

1. Pick a service you use that shows data from another company (a map, a payment, a delivery estimate).
2. Write down what request the app probably makes, and what comes back.
3. Decide how the provider might charge for it: per call, by plan, or free.

## Exam tips

- An **API** is a defined way for software to request data or actions from other software.
- Public APIs create value through **partners, new channels and monetisation**.
- **Apigee** is Google Cloud's **API management** platform: security, rate limits, analytics, developer portal and
  monetisation.
- APIs let you **modernise without rewriting** older systems.

## Key terms

- **API**: application programming interface.
- **API management**: securing, publishing, monitoring and monetising APIs.
- **Rate limit / quota**: a cap on how many calls a consumer can make.
- **Developer portal**: a site where developers find API documentation and sign up.
- **Monetisation**: charging for API use.
