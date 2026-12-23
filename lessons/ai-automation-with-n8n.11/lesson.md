# Keeping records: data tables and Google Sheets

A customer writes in twice about the same invoice. A week later a manager asks whether anyone replied. If the workflow kept no record, nobody can say. Most useful workflows need somewhere to keep records: what came in, when, and what happened to it. n8n gives you two easy places, its own **data tables** and **Google Sheets**, and you can move to a database when you outgrow them.

## Data tables: tables inside n8n

A **data table** is a simple table stored inside n8n. It has named columns and rows, like a small spreadsheet that your workflows read and write.

- **Create one** in your project's **Data tables** tab: use the button at the top right, choose **Create Data table**, give it a name, and start **From scratch** or **Import CSV**. You can also create tables with the Data table node.
- **Column types**: String (text), Number, Boolean (true or false) and Date.
- **No credential needed**: the table lives in n8n, so there is no login to set up.
- **Limits**: data tables are meant for light to moderate data. All tables on an instance share one storage limit, 200 MB by default on a self-hosted n8n (an administrator can change it with `N8N_DATA_TABLES_MAX_SIZE_BYTES`). n8n warns you as you approach the limit, and inserts fail once you reach it. Each table belongs to one project.
- **Export**: download a table as a CSV file from its menu.

## The Data table node

The **Data table** node reads and writes rows. Its main row operations are:

| Operation | What it does |
|---|---|
| Insert | Adds a new row |
| Get | Returns rows that match your conditions |
| Update | Changes the rows that match your conditions |
| Upsert | Updates a matching row, or inserts one if none matches |
| Delete | Removes the rows that match your conditions |

**Conditions** pick the rows: choose a column, a comparison (Equals, Not Equals, Greater Than, Less Than, Is Empty, Is Not Empty and others) and a value, which can be an expression. With several conditions, **Must Match** decides whether any or all must be true. To write values, **Map Each Column Manually** lets you drag fields onto columns; **Map Automatically** works when the field names match the column names exactly. There are also **If Row Exists** and **If Row Does Not Exist** operations, which pass an item on only when a matching row exists or doesn't.

## Google Sheets

The **Google Sheets** node works with a sheet in your Google Drive. It needs a Google credential (OAuth2). Useful operations:

- **Append Row**: add a row at the end.
- **Append or Update Row**: update the row whose matching column has the same value, or append a new one.
- **Update Row**: update an existing row only.
- **Get Row(s)**: look up rows, optionally with filters.

Sheets is the better home when people already work in the sheet: a sales team reviewing leads, or finance checking a list. They can sort, comment and edit without opening n8n.

## Matching columns: update instead of duplicating

Both tools map item fields to columns. When a record can arrive more than once, update it instead of adding a duplicate:

- In a data table, use **Upsert** with a condition such as `email` equals `{{ $json.email }}`.
- In Google Sheets, use **Append or Update Row** and pick a **column to match on**.

Match on something unique, such as a request id or an email address. Never match on a name: two different people can share one.

## Worked example: one request, two homes

A form sends `name`, `email`, `topic` and `message`.

1. **Data table**: a Data table node with **Insert** into the `requests` table. Map each field to its column, add `received_at` from the item, and set `status` to the fixed value `new`.
2. **Google Sheets**: a Google Sheets node with **Append or Update Row** into a sheet with the headers name, email, topic, message and status. Match on `email`, so a second message from the same person updates their row.

Later, a Data table node with **Get** and the condition `status` equals `new` returns every request still waiting.

## Choosing

| Use | When |
|---|---|
| Data table | The workflow's own state: what's new, in progress or replied to |
| Google Sheets | People read or edit the data outside n8n |
| A database | Large volumes, heavy queries, or many systems using the same data |

## Try it

1. In your project, open the **Data tables** tab and create a table `practice_contacts` from scratch with String columns `email` and `note`.
2. Create a workflow with a **Manual Trigger** and an **Edit Fields** node that sets `email` to `asha@example.com` and `note` to `first`.
3. Add a **Data table** node: **Upsert**, table `practice_contacts`, condition `email` equals `{{ $json.email }}`, and map both columns.
4. Run it, then change the note to `second` and run it again. The table still has one row, now with `second`.
5. Clean up: delete the workflow and the `practice_contacts` table.

## Common mistakes

- Using **Insert** for records that can repeat, then finding duplicate rows.
- Matching on a name or a free-text field instead of a unique id or email.
- Keeping thousands of large records in data tables instead of moving to a database.
- Letting people edit a workflow's state by hand in a sheet, then wondering why the workflow is confused.

## Key terms

- **Data table**: a table stored inside n8n, used by workflows without a credential.
- **Upsert**: update a matching row, or insert a new one when none matches.
- **Condition**: a rule (column, comparison, value) that selects rows.
- **Matching column**: a unique column used to find the row to update.
