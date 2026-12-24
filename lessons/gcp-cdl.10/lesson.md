# Types of data: first, second and third party; structured, semi-structured and unstructured

A travel company wants to send better offers. It has its own booking records. An airline partner is willing to share
data on which routes its customers fly. And it could buy weather and events data from a provider. Some of that data
sits neatly in tables; some is in emails, photos and call recordings. Before deciding how to use it, the company needs
to know what kind of data it has. Data is classified in two useful ways: **by where it comes from** and **by its
shape**.

## By where it comes from

- **First-party data** is collected directly by your organisation from your own customers and operations: purchases,
  app activity, support tickets, loyalty programmes. You know how it was collected, and you usually have permission to
  use it for your own services. It is often the most valuable and trusted.
- **Second-party data** is another organisation's first-party data, shared with you directly through a partnership,
  such as the airline sharing route data with the travel company under an agreement.
- **Third-party data** is bought or gathered from outside providers who did not collect it directly from the
  people involved, such as market research, demographic data or weather feeds. It adds breadth, but you must check its
  quality, its source and whether you may use it.

Privacy rules and contracts apply to all three. The further data is from its source, the more you need to check how it
was collected and what you are allowed to do with it.

## By its shape

- **Structured data** fits neatly into rows and columns with a fixed format: a sales table, a customer list, a
  spreadsheet of prices. It is easy to search, sort and analyse with SQL.
- **Semi-structured data** has some organisation, such as tags or key-value pairs, but no fixed table layout. JSON
  files, XML, emails (with headers and a free-text body) and application logs are examples.
- **Unstructured data** has no predefined model: free text, documents, images, audio and video. Most of the world's
  data is unstructured.

Unstructured data used to be hard to analyse. Machine learning and generative AI changed that: models can now read
documents, transcribe calls, describe images and summarise video, so this data can finally be used at scale.

## Where each shape usually lives on Google Cloud

| Shape | Example | Usual home |
|---|---|---|
| Structured | Orders, accounts | A database (Cloud SQL, Spanner) or BigQuery |
| Semi-structured | JSON events, logs | BigQuery (which handles nested data) or Firestore |
| Unstructured | Photos, call recordings, PDFs | Cloud Storage, analysed with AI |

## A worked example

The travel company:

| Data | Source | Shape |
|---|---|---|
| Bookings and payments | First party | Structured |
| Partner airline's route data | Second party | Structured |
| Weather and events feed | Third party | Semi-structured (JSON) |
| Customer emails and call recordings | First party | Unstructured |
| Hotel photos | First party | Unstructured |

It combines first-party bookings with the partner's route data to time offers, uses the weather feed to avoid
promoting a beach trip in a storm, and uses AI to find common complaints in emails and calls.

## Try it

1. Pick a business you know.
2. List five kinds of data it has.
3. Label each one first, second or third party, and structured, semi-structured or unstructured.

## Exam tips

- **First party** = you collected it from your own customers. **Second party** = a partner's first-party data shared
  with you. **Third party** = bought from an outside provider.
- JSON and logs are **semi-structured**. Images, video, audio and free text are **unstructured**.
- AI makes **unstructured** data usable at scale; expect questions linking the two.

## Key terms

- **First-party data**: collected directly from your own customers and operations.
- **Second-party data**: a partner's first-party data shared with you.
- **Third-party data**: data bought from providers who did not collect it directly.
- **Structured data**: data in a fixed rows-and-columns format.
- **Semi-structured data**: data with tags or keys but no fixed table, such as JSON.
- **Unstructured data**: data with no predefined model, such as text, images and video.
