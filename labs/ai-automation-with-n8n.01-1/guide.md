# Lab: Start your own n8n and run a first workflow

**Goal**: get your own n8n running, either self-hosted in Docker or on the n8n Cloud free trial, then build and run a two-node workflow called `Hello n8n` and find its run in the execution history.

**Where and cost**: your own n8n, self-hosted in Docker on your computer (free) or the n8n Cloud free trial in your browser (free for the trial period; check the current trial terms). About 15 minutes, plus the first image download if you use Docker. No API key is needed.

**Before you start**

- Choose one path. Path A (self-hosted) needs a computer that can run Docker Desktop. Path B (n8n Cloud) needs only a browser and an email address.
- If you are not sure which to pick, read about choosing between n8n Cloud and self-hosting first. Every later lab works on either.

## Path A: start n8n in Docker

1. Install **Docker Desktop** from docker.com (on Linux, Docker Engine) and start it. Wait until it shows that Docker is running.
2. Open a terminal (Terminal on macOS or Linux, PowerShell on Windows) and create the volume:

   ```bash
   docker volume create n8n_data
   ```

   Docker prints the name `n8n_data`.
3. Start n8n. Replace `Asia/Kolkata` with your own time zone if it is different, for example `Europe/London`:

   ```bash
   docker run -it --rm --name n8n -p 5678:5678 -e GENERIC_TIMEZONE="Asia/Kolkata" -e TZ="Asia/Kolkata" -e N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true -v n8n_data:/home/node/.n8n n8nio/n8n
   ```

   The first run downloads the image, which can take a few minutes. Wait until the log says the editor is accessible. Leave this terminal open: n8n runs as long as it does.
4. Open **http://localhost:5678** in your browser.
5. Create the owner account: first name, last name, email and a password. This account stays on your computer. If n8n offers a free licence key, you can register or skip; the labs don't need it.

## Path B: start an n8n Cloud trial

1. Go to **n8n.io** and choose the option to get started or start a free trial. The page changes from time to time; follow its current sign-up steps.
2. Sign up with your email address and confirm it if asked.
3. Choose a workspace name when asked, for example `my-n8n-lab`. It becomes part of your n8n address.
4. Open the editor from your n8n dashboard.
5. Find the trial end date on your dashboard and put it in your calendar. Before it ends, download any workflow you want to keep.

## Build the Hello n8n workflow

From here, both paths are the same.

1. On the overview page, choose **Create workflow** (or the button to start from scratch).
2. Click the workflow name at the top of the canvas and rename it to `Hello n8n`. Your edits save automatically as a draft.
3. Click **Add first step** (the plus in the middle of the canvas), search for **Manual Trigger** and add it. In some versions it is listed as "Trigger manually".
4. Click the **+** on the right side of the trigger node, search for **Edit Fields (Set)** and add it.
5. In the Edit Fields node, add a field:
   - Name: `greeting`
   - Type: String
   - Value: `Hello from n8n`
6. Add a second field:
   - Name: `today`
   - Type: String
   - Value: `{{ $now.toFormat('yyyy-MM-dd') }}`

   When you type `{{`, the field switches to an expression. If it doesn't, switch the field from **Fixed** to **Expression** first. The preview below the field shows today's date, for example `2026-12-22`. `$now` is the current date and time, and `toFormat` writes it as year, month and day.
7. Close the node to go back to the canvas.

## Run it and read the result

1. Click **Execute workflow** at the bottom of the canvas. Both nodes show a green tick and an item count of 1.
2. Double-click the **Edit Fields** node. On the right, the output panel shows one item.
3. Switch the output view between **Table** and **JSON**. In Table you see two columns, `greeting` and `today`. In JSON you see the same item as field names and values:

   ```json
   [
     {
       "greeting": "Hello from n8n",
       "today": "2026-12-22"
     }
   ]
   ```

   Your date will be your own today's date.
4. Close the node. At the top of the canvas, open the **Executions** tab. Your run is at the top of the list, marked as successful. Click it to open it, then click the Edit Fields node to see the same output saved with that run.
5. Go back to the **Editor** tab.

## Check your work

You are done when:

- The **Executions** list shows a successful run of `Hello n8n`.
- The Edit Fields output holds `greeting` with the value `Hello from n8n` and `today` with today's date in the form `yyyy-MM-dd`.

## Clean up

Keep n8n and the `Hello n8n` workflow: every later lab uses the same n8n.

- **Path A**: when you finish, press **Ctrl+C** in the terminal to stop the container. Don't delete the `n8n_data` volume: it keeps your work. Next time, run the same `docker run` command and sign in.
- **Path B**: nothing to stop. Keep the trial end date in your calendar.
