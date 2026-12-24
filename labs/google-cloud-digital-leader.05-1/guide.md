# Lab: Query a public dataset in the BigQuery sandbox

**Goal:** run SQL on a real public dataset in BigQuery, see how much data each query processes, and turn the results into business questions.

**Where and cost:** the BigQuery sandbox in the Google Cloud console, with a personal Google account. The sandbox needs no billing account or card, and queries on public datasets within the sandbox limits are free. About 25 minutes.

**Before you start**

- Use a personal Google account.
- You don't need to know SQL already: every query is given below.

## Open BigQuery in sandbox mode

1. Go to **console.cloud.google.com** and sign in.
2. Accept the terms of service if this is your first visit.
3. If you are asked to create a project, select **Create project**, name it `cdl-sandbox`, and select **Create**.
4. In the search bar at the top, type `BigQuery` and open **BigQuery**. If you see a **sandbox** banner, that confirms you're in the free sandbox; no billing account is needed.

## Open a public dataset

1. In the **Explorer** panel, select **+ Add** (or **Add data**), then **Public datasets** or **Star a project by name**, and add the project `bigquery-public-data`.
2. Expand `bigquery-public-data` and find the dataset **austin_bikeshare**.
3. Select the table **bikeshare_trips**.
4. Open the **Schema** tab and read the column names, such as `start_time`, `start_station_name` and `duration_minutes`.
5. Open the **Preview** tab to see some rows. Preview doesn't run a query and processes no data.

## Run a query and note the data processed

1. Select **Compose new query** (or the **+** tab to open an editor).
2. Paste this query:

   ```sql
   SELECT
     EXTRACT(YEAR FROM start_time) AS year,
     EXTRACT(MONTH FROM start_time) AS month,
     COUNT(*) AS trips
   FROM `bigquery-public-data.austin_bikeshare.bikeshare_trips`
   GROUP BY year, month
   ORDER BY year, month;
   ```

3. Before running, look at the message near the editor that says how much data **this query will process**. Note it.
4. Select **Run**. The results show trips per month. In the **Job information** tab, note **Bytes processed**.
5. BigQuery reads only the columns a query uses. Because this query reads one column, it processes far less than the whole table.

## Ask Gemini for a query

1. If **Gemini in BigQuery** is available to you (a Gemini or pencil icon near the editor), ask it: `Find the 10 busiest start stations in the Austin bike share trips table.` Otherwise, ask the same in the Gemini app at **gemini.google.com**.
2. Compare its suggestion with this query, then run one of them:

   ```sql
   SELECT start_station_name, COUNT(*) AS trips
   FROM `bigquery-public-data.austin_bikeshare.bikeshare_trips`
   GROUP BY start_station_name
   ORDER BY trips DESC
   LIMIT 10;
   ```

3. Check that the result lists 10 stations with their trip counts.

## Save the query and write business questions

1. Select **Save** > **Save query**, name it `busiest-stations`, and save it. If BigQuery asks you to enable an API to store saved queries, accept it.
2. In your notes, write two business questions a bike-share manager could answer with this data, for example:
   - "Which stations need more bikes on weekday mornings?"
   - "In which months should we schedule maintenance, when trips are lowest?"

## Check your work

You ran at least two queries on a public dataset, noted the bytes processed, saved one query and wrote two business questions.

## Clean up

Nothing costs money in the sandbox. Keep the project if you plan to do the Data Studio lab next: it uses the same table. Otherwise, delete the project you created only for this lab: **IAM and Admin** > **Settings** > **Shut down**.
