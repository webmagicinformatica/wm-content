# Why data matters, and databases vs data warehouses vs data lakes

A clothing retailer has data everywhere: every sale in its checkout system, every click on its website, every
customer review, every delivery from its suppliers. Used well, that data tells it which products to reorder, which
customers are about to leave and where to open the next store. Kept in the wrong place, it is just cost. This lesson
explains why data is valuable and how three kinds of data store, **databases**, **data warehouses** and **data lakes**,
serve different purposes.

## Why data is valuable

- **Real-time insight**: seeing what is happening now (sales today, stock running low, a website error) so you can act
  while it still matters.
- **Spotting trends**: noticing patterns over time, such as a product selling faster in one region.
- **Better decisions**: replacing guesswork and opinion with evidence when choosing prices, products or locations.
- **Fuelling AI**: machine learning and generative AI learn from and are grounded in data; without good data, AI gives
  poor answers.

## Databases: running the business

A **database** stores the current data an application needs for its day-to-day work: customer accounts, orders,
stock levels. It is built for many small, fast reads and writes at the same time, and for keeping each transaction
correct (an order is either saved completely or not at all). This is called **transactional** or **operational** work.

On Google Cloud, examples include **Cloud SQL**, **AlloyDB**, **Spanner**, **Bigtable** and **Firestore**.

## Data warehouses: understanding the business

A **data warehouse** collects cleaned, structured data from many sources (sales, marketing, finance, the website) into
one place designed for **analysis**: large queries across millions or billions of rows, reports and dashboards. It
answers questions like "which products sold best by region last quarter?"

On Google Cloud, the data warehouse is **BigQuery**.

## Data lakes: keeping everything for later

A **data lake** stores large amounts of **raw data in any format**, structured or not (logs, images, video, sensor
readings, documents), cheaply, until someone needs it. Data is kept as it arrived; it is shaped only when it is used.
Data scientists and AI projects often start in the lake.

On Google Cloud, data lakes are usually built on **Cloud Storage**.

## The lakehouse

Many organisations now combine the two: data stays in open formats in the lake, and a warehouse engine queries it in
place. This is called a **lakehouse**. On Google Cloud, BigQuery can query data stored in Cloud Storage, so the
warehouse and the lake work as one.

## Comparing the three

| | Database | Data warehouse | Data lake |
|---|---|---|---|
| Purpose | Run the business | Understand the business | Keep everything for later |
| Data | Current, structured | Cleaned, structured, historical | Raw, any format |
| Typical work | Many small transactions | Large analytical queries | Exploration, AI, archives |
| Google Cloud | Cloud SQL, Spanner, Firestore | BigQuery | Cloud Storage |

## A worked example

The retailer:

- Its **checkout and website** use a database to save each order safely.
- Each night, order, stock and marketing data flow into **BigQuery**, where analysts build dashboards on sales by
  region.
- Website click logs, product photos and customer reviews land in a **data lake** in Cloud Storage, where a data
  science team trains a model that recommends products.

## Try it

1. Think of an app you use every day, such as a bank or a shopping app.
2. Write one piece of data it keeps in a database, one question a data warehouse could answer for the company, and one
   kind of raw data it might keep in a data lake.

## Exam tips

- **Database = transactions** (run the business). **Warehouse = analysis** (understand the business). **Lake = raw
  data in any format** (keep for later).
- **BigQuery** is the data warehouse; it is not the database behind an app's checkout.
- Unstructured data such as images and video points to a **data lake** on Cloud Storage.
- Data is valuable when it leads to **decisions and action**, including AI.

## Key terms

- **Database**: stores current data for an application's transactions.
- **Data warehouse**: stores cleaned, structured data from many sources for analysis.
- **Data lake**: stores raw data in any format at low cost.
- **Lakehouse**: a data lake that a warehouse engine can query in place.
- **Transactional workload**: many small reads and writes that must each be correct.
