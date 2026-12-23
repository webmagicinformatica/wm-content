# Lab: Back up your n8n and update it safely

**Goal:** Save the two things that make your n8n recoverable, the encryption key and an export of your workflows, then update n8n to a pinned version and check that every workflow and credential still works.

**Where and cost:** Your own n8n. Most steps are for the self-hosted Docker setup and run in a terminal on your computer; the n8n Cloud path is one short step. About 15 minutes. It costs nothing: Docker images and the n8n CLI are free, and no AI calls are needed apart from one optional test run.

## Before you start

- Continue with the n8n you have used in every lab, with 'Request desk', 'AI sandbox' and your credentials in it.
- Self-hosted: n8n is running in a terminal from the `docker run` command with `--name n8n`. Open a **second terminal** for the commands below; the first one keeps showing the n8n logs.
- Have your password manager open.

## Step 1: Save the encryption key (self-hosted)

1. In the second terminal, print the config file from the data folder inside the volume:

   ```bash
   docker exec -u node -it n8n cat /home/node/.n8n/config
   ```

   You should see one short line of JSON with an `encryptionKey` field and a long random value.
2. Copy that value into a new password manager entry named `n8n encryption key (my laptop)`. Don't save it in a text file, a chat or a Git repository.
3. If you started n8n with the `N8N_ENCRYPTION_KEY` variable instead, that variable's value is your key: store it the same way.

## Step 2: Export your workflows with the n8n CLI (self-hosted)

1. Create a backup folder inside the container:

   ```bash
   docker exec -u node -it n8n mkdir -p /home/node/.n8n/backup
   ```

2. Export all workflows into one file:

   ```bash
   docker exec -u node -it n8n n8n export:workflow --all --output=/home/node/.n8n/backup/workflows.json
   ```

   The command reports how many workflows it exported.
3. Optional: export the credentials too. Without `--decrypted` they stay encrypted, so the file is only useful together with the key from Step 1:

   ```bash
   docker exec -u node -it n8n n8n export:credentials --all --output=/home/node/.n8n/backup/credentials.json
   ```

4. Copy the files out of the container to the folder your terminal is in:

   ```bash
   docker cp n8n:/home/node/.n8n/backup/workflows.json ./workflows.json
   ```

   Do the same for `credentials.json` if you exported it. Open `workflows.json` in a text editor and check that you can find `Request desk` in it.

## Step 3: Check your version and read the release notes (self-hosted)

1. In the n8n editor, open the help menu at the bottom of the left sidebar and choose **About n8n**; note the version. If the menu has moved, run `docker exec -u node -it n8n n8n --version` instead.
2. Open the n8n release notes in the documentation (docs.n8n.io) and find the newest stable version. Read its notes and any breaking changes for the versions between yours and the newest. Look for nodes you use, such as the Information Extractor or the Data table node.
3. Write the version you choose, for example `n8nio/n8n:<version>`, next to your key in the password manager, together with the version you are on now.

## Step 4: Pull the pinned image and restart (self-hosted)

1. In the first terminal, stop n8n with **Ctrl+C**. Because of `--rm`, the container is removed, but the `n8n_data` volume keeps everything.
2. Pull the version you chose, replacing `<version>` with the exact number:

   ```bash
   docker pull n8nio/n8n:<version>
   ```

3. Start n8n again with the same volume, now with the version tag at the end:

   ```bash
   docker run -it --rm --name n8n -p 5678:5678 -e GENERIC_TIMEZONE="Asia/Kolkata" -e TZ="Asia/Kolkata" -e N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true -v n8n_data:/home/node/.n8n n8nio/n8n:<version>
   ```

   Use your own time zone if it differs. The logs end with the editor address.
4. Open http://localhost:5678, sign in, and check **About n8n** shows the new version. If you were already on the newest version, the restart still proves the routine works.
5. Test: open 'AI sandbox' and run it once, so the model credential is decrypted and used. Open 'Request desk' and check no node shows a warning.

## Step 5: n8n Cloud path

1. Open each workflow you want to keep ('Request desk', 'Daily digest', 'Desk assistant', 'Error alerts', 'Triage eval' and the others), open the workflow menu (the three dots at the top) and choose **Export JSON** (older menus call it **Download**). Each one saves as a JSON file.
2. Note the trial end date shown in your n8n Cloud account, and put it in your calendar. n8n Cloud handles the server backups and updates for you; credentials are not part of the downloaded files, so you would create them again elsewhere.

## Check your work

- You have a `workflows.json` export (or downloaded workflow files on Cloud) stored on your computer.
- Self-hosted: the encryption key is in your password manager, not in any file.
- n8n restarts on the pinned version with all workflows listed, and 'AI sandbox' runs with its credential working.

## Clean up

- Store `workflows.json` (and `credentials.json`, if you made it) somewhere private: they contain your workflows and your encrypted credentials.
- The backup folder inside the container is in the `n8n_data` volume, so it stays there. Delete it if you don't need it:

  ```bash
  docker exec -u node -it n8n rm -r /home/node/.n8n/backup
  ```

- Keep n8n running on the pinned version for the capstone lab.
