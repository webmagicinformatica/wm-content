# Lab: Build a dashboard in Data Studio from BigQuery

**Goal:** build a small, interactive dashboard on BigQuery data, and see what business intelligence looks like from the viewer's side.

**Where and cost:** Data Studio (formerly Looker Studio) and the BigQuery sandbox, with the same personal Google account. Both are free. About 25 minutes.

**Before you start**

Continue with the personal Google account and the bike-share table you used in the BigQuery sandbox lab (`bigquery-public-data.austin_bikeshare.bikeshare_trips`).

## Create a report and connect BigQuery

1. Open **datastudio.google.com**. Data Studio was called Looker Studio until April 2026; older guides use that name.
2. Select **Blank report** (or **Create** > **Report**).
3. In **Add data to report**, choose the **BigQuery** connector. Authorise it if asked.
4. Choose **Public datasets**, then select your sandbox project for billing (the sandbox is free), then `austin_bikeshare` > `bikeshare_trips`. If public datasets aren't listed, choose **Custom query** instead, select your sandbox project for billing, and paste this query:

   ```sql
   SELECT * FROM `bigquery-public-data.austin_bikeshare.bikeshare_trips`
   ```
5. Select **Add**, then **Add to report**.

## Add three charts

1. **Scorecard for total trips:** select **Add a chart** > **Scorecard**. Set the metric to **Record Count**. Place it at the top left.
2. **Time series of trips by month:** select **Add a chart** > **Time series**. Set the dimension to `start_time`, and change its type to **Year Month** if needed. Set the metric to **Record Count**.
3. **Top 10 stations table:** select **Add a chart** > **Table**. Set the dimension to `start_station_name` and the metric to **Record Count**. In the **Setup** panel, set **Rows per page** to `10` and sort by Record Count descending.

Each chart queries BigQuery directly, so the numbers come from the data in the table, not from a copy.

## Add controls

1. Select **Add a control** > **Date range control** and place it at the top. Choose a range such as the last full year in the data.
2. Select **Add a control** > **Drop-down list**. Set its control field to `start_station_name`.
3. Select **View** (top right) to switch to viewer mode.
4. Change the date range and pick one station. Check that the scorecard, the time series and the table all update.

## Think like a business user

1. Write a one-paragraph note in a text box on the report (**Insert** > **Text**): who in the business would use this dashboard, and what decision it supports. For example: "The operations manager uses it each Monday to decide where to move bikes."
2. Notice that the metric "trips" is defined inside this one report. In a large company, another team could define it differently. That is the gap Looker's semantic model closes, by defining each metric once for everyone.

## See the viewer's experience

1. Select **Share**. Add another Google account you own as a **Viewer**, or create a **view-only link** if you have no second account.
2. Open the report as that viewer (in another browser or a private window). Check that you can use the controls but can't edit the charts.

## Check your work

Your report has a scorecard, a time series, a top-10 table and working date and station controls, plus your note.

## Clean up

Nothing to pay. Remove the viewer you added (**Share** > remove the person, or turn off the link). Delete the report if you don't want to keep it: on the Data Studio home page, open the report's menu and select **Remove**. If you created the `cdl-sandbox` project only for these two labs, delete it too: in the Google Cloud console, **IAM and Admin** > **Settings** > **Shut down**.
