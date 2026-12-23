# Self-hosting n8n properly: Postgres, backups, updates and the encryption key

Your request desk runs every day now. Then one morning the computer that hosts n8n won't start, and every workflow and every saved login lives on it. Running n8n with one `docker run` command is fine for learning. Running it for real needs four more things: the right database, backups that actually restore, a safe way to update, and a protected encryption key.

## SQLite to start, Postgres for real use

Out of the box, n8n stores workflows, credentials and execution history in **SQLite**, a small database kept as one file inside the n8n data folder (`/home/node/.n8n` in the container, which is your `n8n_data` volume). SQLite is fine for learning and for light use by one person.

For real use, the usual choice is **Postgres**, a full database server that copes better with more data and more activity, and that you can back up with standard database tools. You switch n8n to it with environment variables:

- `DB_TYPE=postgresdb`
- `DB_POSTGRESDB_HOST`, `DB_POSTGRESDB_PORT`, `DB_POSTGRESDB_DATABASE`, `DB_POSTGRESDB_USER`, `DB_POSTGRESDB_PASSWORD` (and optionally `DB_POSTGRESDB_SCHEMA`)

Even with Postgres, keep the data folder in a volume. It still holds important files, including the encryption key.

## Docker Compose runs both

Two containers started by hand are easy to get wrong. **Docker Compose** describes them in one file, `compose.yml`, and starts them with one command. n8n's Docker Compose guide is the documented way for a longer-running setup; check it for the current full file. A minimal version looks like this:

```yaml
services:
  postgres:
    image: postgres:18
    restart: always
    environment:
      POSTGRES_USER: n8n
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: n8n
      PGDATA: /var/lib/postgresql/data
    volumes:
      - db_storage:/var/lib/postgresql/data

  n8n:
    image: n8nio/n8n:${N8N_VERSION}
    restart: always
    ports:
      - "127.0.0.1:5678:5678"
    environment:
      DB_TYPE: postgresdb
      DB_POSTGRESDB_HOST: postgres
      DB_POSTGRESDB_PORT: 5432
      DB_POSTGRESDB_DATABASE: n8n
      DB_POSTGRESDB_USER: n8n
      DB_POSTGRESDB_PASSWORD: ${POSTGRES_PASSWORD}
      GENERIC_TIMEZONE: Asia/Kolkata
      TZ: Asia/Kolkata
    volumes:
      - n8n_data:/home/node/.n8n
    depends_on:
      - postgres

volumes:
  n8n_data:
  db_storage:
```

Next to it, a `.env` file sets `N8N_VERSION` (an exact version tag) and `POSTGRES_PASSWORD` (a long random password). Keep `.env` readable only by you and out of any Git repository. The documentation sets `PGDATA` for Postgres 18 so the database stays in the folder the volume covers; don't remove it. Start everything with `docker compose up -d` and check it with `docker compose ps`. The port is bound to `127.0.0.1`, so only a reverse proxy on the same server can reach it.

## The encryption key

On first start, n8n creates a random **encryption key** and saves it in a file named `config` in the data folder (`/home/node/.n8n/config` in Docker). Every credential you save, from a Gmail login to a model API key, is encrypted with it.

- **If you lose the key, n8n can't decrypt your stored credentials** and you must create them all again.
- n8n won't start with a different key on an existing database, so you can't simply swap it.
- You can set the key yourself with the `N8N_ENCRYPTION_KEY` environment variable before the first start.

Copy the key to a password manager or secrets manager, away from the server. Never commit it to Git or paste it into a chat.

## A complete backup

A backup you can restore has two parts, stored separately:

| Part | What it is | How |
|---|---|---|
| Data | The `n8n_data` volume, plus the Postgres database if you use one | Copy the volume; dump Postgres with its own tools, for example `pg_dump`, on a schedule |
| Key | The encryption key | Saved once in your password manager |

The n8n command line can also export workflows and credentials to files, which is handy for a quick copy or a move. Inside the container:

```bash
docker exec -u node -it n8n n8n export:workflow --backup --output=/home/node/.n8n/backup/workflows/
docker exec -u node -it n8n n8n export:credentials --backup --output=/home/node/.n8n/backup/credentials/
```

The exported credentials stay **encrypted** unless you add `--decrypted`, which writes every secret in plain text. These exports don't include users, execution history or settings, so they add to the full backup; they don't replace it.

## A safe update routine

Updates bring fixes and security patches, and sometimes breaking changes. n8n 3.0, for example, removed old nodes such as Function and Cron, and workflows that still used them failed. Use the same routine every time:

1. **Pin a version tag** (`n8nio/n8n:<version>`) instead of `latest`, so nothing changes until you choose.
2. **Read the release notes** and the breaking changes for every version between yours and the new one.
3. **Back up** the data and confirm you have the key.
4. **Pull and restart**: change the tag in `.env`, then `docker compose pull` and `docker compose up -d`.
5. **Test** your important workflows, and note the old tag in case you need to go back.

n8n suggests updating often, at least monthly, so you never have to jump many versions at once.

## Security basics

- **HTTPS in front of n8n** through a reverse proxy, a web server that holds the certificate and passes traffic on to n8n.
- **Only port 443 open** to the internet. Port 5678 stays private behind the proxy.
- **A strong owner password and two-step sign-in**: turn on 2FA in your personal settings.
- **Keep it updated**, with the routine above.

## When n8n Cloud is the better choice

Self-hosting means someone looks after the server, the backups and the updates. If nobody on your team will do that, n8n Cloud handles all of it for a monthly fee; check the current pricing page.

## Try it

1. On your self-hosted n8n, run `docker exec -u node -it n8n cat /home/node/.n8n/config` while n8n is running.
2. Copy the `encryptionKey` value into your password manager, with a note naming the instance.
3. Run the `export:workflow` command above and list the files with `docker exec -u node -it n8n ls /home/node/.n8n/backup/workflows`.
4. Clean up: delete the export folder inside the container with `docker exec -u node -it n8n rm -r /home/node/.n8n/backup` if you don't need it.

## Common mistakes

- Backing up the database but not the encryption key, so the restored credentials can't be read.
- Running `latest` and updating by accident when the container restarts.
- Keeping a `--decrypted` credentials export lying around in plain text.
- Exposing port 5678 straight to the internet instead of going through HTTPS.
- Never testing a restore, so the first test is the real emergency.

## Key terms

- **SQLite**: n8n's default database, a single file in the data folder.
- **Postgres**: a database server, the usual choice for production n8n.
- **Docker Compose**: a file that describes several containers and starts them with one command.
- **Encryption key**: the secret that encrypts stored credentials; kept in the `config` file or set with `N8N_ENCRYPTION_KEY`.
- **Version tag**: the exact image version you run, such as `n8nio/n8n:<version>`.
- **Reverse proxy**: a web server in front of n8n that handles HTTPS.
