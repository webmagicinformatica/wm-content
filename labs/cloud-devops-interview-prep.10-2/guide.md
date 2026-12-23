# Lab: Set up a job-search tracker with GitHub Projects

**Goal:** Create a private GitHub Project named "Job search" with a board whose columns are your application stages, add fields for the details you track, add five real roles from your target list, link the project to `career-kit` and write your weekly routine in the repository README.

**Where and cost:** GitHub Projects on github.com, linked to your private `career-kit` repository. Allow about 12 minutes. Free: Projects are included in a free GitHub account.

## Before you start

- Sign in to github.com. You need your `career-kit` repository.
- Have five real roles ready from your target list, each with the company name, the job link and a next step (for example "Ask a former classmate for a referral").
- Projects labels change from time to time; if a button name differs slightly, use the closest match in the same place.

## Step 1: Create the "Job search" board

1. Click your profile picture (top right) and choose **Your projects**. You can also open `https://github.com/<your-username>?tab=projects`.
2. Click **New project**.
3. In the dialog, under **Start from scratch**, choose **Board**.
4. Set **Project name:** `Job search` and click **Create project**.

The project opens in a board layout with columns that come from the built-in **Status** field, usually **Todo**, **In Progress** and **Done**.

5. Check that the project is private, because it holds your job search. Click the **...** menu at the top right of the project and choose **Settings**. Under **Visibility**, make sure **Private** is selected. Leave the settings page open for the next step.

## Step 2: Set the five columns

On a board, each column is one option of the **Status** single-select field, so you change the columns by editing that field's options.

1. In project **Settings**, under **Custom fields** in the left sidebar, click **Status**.
2. Rename the existing options by clicking each name and typing over it:
   - `Todo` becomes `Saved`
   - `In Progress` becomes `Applied`
   - `Done` becomes `Interviewing`
3. Click **+ Add option** and add `Offer`, then click **+ Add option** again and add `Closed`.
4. Check the order is Saved, Applied, Interviewing, Offer, Closed. Drag an option by its handle if it is out of place. Changes save as you make them; if a **Save** button appears, click it.

## Step 3: Add the custom fields

Still in **Settings**, under **Custom fields**, click **+ New field** for each of these. Type the **Field name**, pick the **Field type** and click **Save**:

| Field name | Field type |
|---|---|
| `Company` | Text |
| `Link` | Text |
| `Date applied` | Date |
| `Next step` | Text |
| `Next step date` | Date |

Then go back to the board (click the project name at the top) and show the fields on the cards: click the small arrow on the view tab (**View 1**), choose **Fields**, and tick **Company**, **Date applied**, **Next step** and **Next step date**. Click **Save** on the view if it shows unsaved changes. Optionally, double-click **View 1** and rename it `Board`.

## Step 4: Add five real roles

1. At the bottom of the **Saved** column, click **+ Add item**.
2. Type the item title as `<Role> - <Company>`, for example `DevOps Engineer - Example Corp`, and press **Enter**. This creates a draft item that lives only in the project.
3. Click the new card to open its side panel and fill in:
   - **Company:** the company name
   - **Link:** the job posting URL
   - **Next step:** for example `Tailor resume and apply`
   - **Next step date:** the day you plan to do it
   - **Date applied:** leave empty until you apply
4. Close the panel and repeat for the other four roles.
5. For any role you have already applied to, set **Date applied** and drag the card to **Applied** (or to the right stage). Dragging a card changes its **Status**.

## Step 5: Link the project to `career-kit`

1. Open `career-kit` and click the **Projects** tab. If you don't see it, go to **Settings > General > Features** in the repository and tick **Projects**.
2. Click **Link a project**, search for `Job search` and select it.

The project now appears on the repository's **Projects** tab.

3. Copy the project's URL from your browser's address bar. It looks like `https://github.com/users/<your-username>/projects/<number>`.

## Step 6: Write your weekly routine in the README

1. On the `career-kit` **Code** tab, open `README.md` and click the **pencil icon** (**Edit this file**).
2. Add this section at the end, with your project URL and your own targets:

   ```markdown
   ## Weekly job-search routine

   Tracker: [Job search board](https://github.com/users/<your-username>/projects/<number>)

   - **Applications:** a few tailored applications to roles on my target list
   - **Referrals:** two short, specific referral requests
   - **Practice:** one mock interview or redo of a weak answer
   - **Project:** one small improvement to my portfolio
   - **Follow-ups:** one polite follow-up for applications with no reply after a week or two; a thank-you after every interview
   - **Review (Friday, 15 minutes):** update every card's stage and next step, plan next week
   - **Every few weeks:** count how far applications got and fix the stage the numbers point to
   ```

3. Click **Commit changes...**, set **Commit message:** `Add weekly job-search routine`, keep **Commit directly to the `main` branch**, and click **Commit changes**.
4. Click the link in the rendered README and check it opens your board.

## Command-line fallback

With the GitHub CLI signed in, you can create the project, fields, an item and the link. Edit the Status options (the columns) in the web interface, as in Step 2.

```bash
gh auth refresh -s project
gh project create --owner "@me" --title "Job search"
gh project list --owner "@me"
```

Use the project number from the list in place of `5`:

```bash
gh project field-create 5 --owner "@me" --name "Company" --data-type TEXT
gh project field-create 5 --owner "@me" --name "Link" --data-type TEXT
gh project field-create 5 --owner "@me" --name "Date applied" --data-type DATE
gh project field-create 5 --owner "@me" --name "Next step" --data-type TEXT
gh project field-create 5 --owner "@me" --name "Next step date" --data-type DATE
gh project item-create 5 --owner "@me" --title "DevOps Engineer - Example Corp"
gh project link 5 --owner "@me" --repo <your-username>/career-kit
```

Each command confirms what it created. Fill in the field values on the board.

## Check your work

- The "Job search" project is private, uses a board layout, and shows five columns: Saved, Applied, Interviewing, Offer and Closed.
- It has the custom fields Company, Link, Date applied and Next step (plus Next step date).
- At least five real roles are on the board, each with a next step and a date.
- The project appears on the `career-kit` **Projects** tab, and the README has a "Weekly job-search routine" section with a working link to the board.

## Clean up

None. Keep using the board during your job search: move cards as things change, update each next step, and review it every week.
