# Lab: Check public holidays with the HTTP Request node

**Goal:** Call a real web API from n8n. The HTTP Request node fetches this year's public holidays for a country from the free Nager.Date API, and an Edit Fields node works out whether today is one of them, as a single true or false value that a scheduled report can use later.

**Where and cost:** Your own n8n, self-hosted in Docker or on the n8n Cloud free trial. About 10 minutes. Free: the Nager.Date public holidays API needs no account and no key.

## Before you start

- Continue in the `Request desk` workflow from the previous lab. You'll attach the new nodes to the **Manual Trigger** you added for the `Get new requests` test branch, so the form path isn't touched.
- Nager.Date covers many countries, but not all. India (`IN`) isn't in its list at the time of writing, so this lab uses Singapore (`SG`). You can see every supported code at `https://date.nager.at/api/v3/AvailableCountries`.

## Step 1: Call the holidays API

1. Select **+** on the Manual Trigger's output (next to the connection to `Get new requests`) and add an **HTTP Request** node.
2. **Method:** `GET`. You're only reading data.
3. **URL:** switch the field to **Expression** and enter:

```text
https://date.nager.at/api/v3/PublicHolidays/{{ $now.year }}/SG
```

   The preview under the field shows the full address with the current year, for example `https://date.nager.at/api/v3/PublicHolidays/2026/SG`.

4. **Authentication:** **None**. This API is public.
5. Leave **Send Query Parameters**, **Send Headers** and **Send Body** off.
6. Rename the node `Get public holidays` and select **Execute step**.

## Step 2: Read the response

The API answers with a JSON list, and n8n turns it into one item per holiday. For Singapore in 2026 you should see 11 items. Switch the output panel between **Table** and **JSON** and look at one item:

```json
{
  "date": "2026-01-01",
  "localName": "New Year's Day",
  "name": "New Year's Day",
  "countryCode": "SG",
  "fixed": false,
  "global": true,
  "counties": null,
  "launchYear": null,
  "types": ["Public"]
}
```

- `date`: the holiday's date, written as year-month-day.
- `localName` and `name`: the name in the local language and in English.
- `countryCode`: the two-letter country code you asked for.
- `global`: `true` when the holiday applies to the whole country. When it's `false`, `counties` lists the regions where it applies.
- `types`: the kind of holiday, such as `Public` or `Bank`.
- `fixed` and `launchYear`: extra details you can ignore here.

## Step 3: Work out whether today is a holiday

1. Select **+** after `Get public holidays` and add an **Edit Fields (Set)** node.
2. Open the node's **Settings** tab and turn on **Execute Once**. Without it, the node would run once for each of the 11 holiday items. With it, it runs once and gives one answer.
3. Back on the **Parameters** tab, select **Add Field** twice:
   - Name `today`, type **String**, value (Expression): `{{ $now.toFormat('yyyy-MM-dd') }}`
   - Name `is_holiday`, type **Boolean**, value (Expression):

```text
{{ $('Get public holidays').all().some(item => item.json.date === $now.toFormat('yyyy-MM-dd')) }}
```

4. Rename the node `Is today a holiday` and select **Execute step**.

Read the expression from left to right: take all the items from `Get public holidays`, and check whether **some** of them (at least one) have a `date` equal to today's date. The result is `true` or `false`. `$now` uses your n8n's time zone, so "today" is today where your instance runs.

The output is one item, for example `today: 2026-12-22` and `is_holiday: false`.

## Step 4: Prove it can say true

Today may not be a holiday, so test the other case.

1. In `is_holiday`, temporarily replace `$now.toFormat('yyyy-MM-dd')` with `$now.startOf('year').toFormat('yyyy-MM-dd')`. That's 1 January of this year, New Year's Day in Singapore.
2. Select **Execute step**. `is_holiday` is now `true`.
3. Change the expression back to `$now.toFormat('yyyy-MM-dd')` and run it once more.

## Step 5: Try another country

1. In `Get public holidays`, change `SG` at the end of the URL to `GB` and run the node. You get the United Kingdom's holidays. Find one where `global` is `false`, such as Saint Andrew's Day, and read its `counties`: it applies only in Scotland (`GB-SCT`).
2. Now try `IN`. The API answers with an empty response (status 204, No Content), not an error, so you get no holiday items. That's a useful lesson: an API can succeed and still return nothing, so check what it covers.
3. Set the country back to `SG`, or to your own country's code if it's in the list, and run the branch again.

## Check your work

- `Get public holidays` returns this year's public holidays as items, one per holiday, each with a `date` and a `name`.
- `Is today a holiday` returns one item with `is_holiday` set to `true` or `false` for today.

## Clean up

Nothing to clean up outside n8n: the public API needs no account, and nothing was created there. Keep both nodes in `Request desk`. When you build the scheduled report later, you can copy them (select both, Ctrl+C, then paste into the other workflow) so the report knows when it's a holiday.
