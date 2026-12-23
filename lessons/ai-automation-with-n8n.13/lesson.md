# The HTTP Request node: any app with an API

Your team's ticketing tool isn't in n8n's list of integrations. Or it is, but the operation you need isn't offered. You're usually not stuck: if the app has an **API**, the **HTTP Request** node can talk to it.

## An API in plain words

An **API** (application programming interface) is a web address that an app answers with data instead of a web page. You send a **request**; the app sends back a **response**, usually in **JSON**, the same field-and-value format as n8n items. Every app that offers an API documents it: the addresses, what to send and what comes back. That documentation is your map.

## The parts of a request

| Part | What it is | Example |
|---|---|---|
| Method | What you want to do | GET reads data; POST sends new data |
| URL | The address of the resource | `https://api.example.com/v1/tickets` |
| Query parameters | Filters added after a `?` | `?status=open` |
| Headers | Extra information about the request | `Accept: application/json` |
| Body | The data you send, mostly with POST | A new ticket's title and description |

Other methods exist, such as PUT and PATCH to change data and DELETE to remove it. In the node, **Send Query Parameters**, **Send Headers** and **Send Body** switch on each part, and you enter name and value pairs (or JSON).

## Authentication: always through a credential

Most APIs need to know who is calling. In the node's **Authentication** setting:

- **Predefined Credential Type**: choose this when n8n already has a credential for the app. It's the easiest option, and it lets you call operations the app's own node doesn't offer.
- **Generic Credential Type**: for any other API. Options include **Header Auth** (a key in a named header), **Bearer Auth** (a token), **Basic Auth** (username and password), **OAuth2** and **Query Auth**.

Save the key inside the credential and select the credential by name. Never type a key into a header field or the URL: it would travel with the workflow, in every export and every copy.

## Import a cURL command

Many API docs show examples as **cURL** commands, a command-line way to send a request. In the node's **Parameters** tab, select **Import cURL**, paste the command and select **Import**. n8n fills in the method, URL, headers and body. Importing replaces the node's current settings. If the example contains a key, move it into a credential and delete it from the imported header.

## Reading the response

Run the node and look at the output panel. If the API returns a list, n8n turns each entry into its own item. Useful **options**:

- **Response**: by default the node returns the body and fails on any status that isn't a success (2xx). **Include Response Headers and Status** returns the status code too; **Never Error** lets the workflow continue and handle errors itself.
- **Pagination**: some APIs return results in pages. Pagination makes the node fetch every page instead of only the first.
- **Batching**: the node runs once per input item, so 100 items means 100 requests. **Items per Batch** and **Batch Interval** send them in small groups with a pause, which helps with an API's rate limits.
- **Timeout**: how long to wait, in milliseconds, before giving up on a slow request.

## Worked example: public holidays

The free Nager.Date API returns a country's public holidays and needs no key.

- **Method**: GET
- **URL**: `https://date.nager.at/api/v3/PublicHolidays/2026/SG`
- **Authentication**: None

The response is a JSON list, and n8n turns it into one item per holiday. Each item has these fields:

- `date`: the date, such as `2026-01-01`
- `localName` and `name`: the holiday's name in the local language and in English
- `countryCode`: the two-letter country code
- `global`: `true` if it applies to the whole country; if `false`, `counties` lists the regions
- `types`: such as `Public` or `Bank`
- `fixed` and `launchYear`: extra details you can usually ignore

Not every country is covered. If a country isn't in the API's list (see `https://date.nager.at/api/v3/AvailableCountries`), the API answers with an empty response instead of an error, so check the list first.

## Dedicated node or HTTP Request?

If n8n has a node for the app and the operation you need, use it: it handles the details and the credential for you. When there isn't one, the HTTP Request node covers almost any service with an API.

## Try it

1. Create a workflow with a **Manual Trigger** and an **HTTP Request** node.
2. Set **Method** to GET and **URL** to `https://date.nager.at/api/v3/PublicHolidays/2026/SG`. Leave **Authentication** as None.
3. Run the node. Count the items in the output and open one in JSON view.
4. Change `SG` to `GB` and run it again. Find a holiday where `global` is false and read its `counties`.
5. Clean up: delete the workflow.

## Common mistakes

- Typing an API key into a header field or the URL instead of a credential.
- Using POST to read data, or GET to create something.
- Forgetting that the node runs once per item, then hitting an API's rate limit.
- Reading only the first page of a paged API.
- Building a long HTTP request when a dedicated node already does the job.

## Key terms

- **API**: a web address an app answers with data, usually JSON.
- **Method**: the kind of request, such as GET (read) or POST (send).
- **Query parameter**: a filter added to the URL after `?`.
- **Header**: extra information sent with a request.
- **Pagination**: an API returning results in pages.
- **cURL**: a command-line tool whose commands you can import into the node.
