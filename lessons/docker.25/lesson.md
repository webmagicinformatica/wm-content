# Backups and restores: pg_dump, volume tarballs and moving data

Someone runs `docker compose down -v` on the wrong terminal, and the database volume is gone. Whether that is a bad afternoon or a disaster depends on one thing: a recent backup that you know restores. Containers make backups easier than you might expect, because the database tools are already inside the image and a throwaway container can read any volume.

## Two kinds of backup

| | Logical backup (`pg_dump`) | Volume backup (tarball) |
|---|---|---|
| What it holds | SQL statements or a dump archive of one database | A copy of the raw data files |
| Needs the database | Running | Stopped, for a consistent copy |
| Restores into | Any server of the same or a newer major version | The same major version and image layout |
| Size | Small, compresses well | The whole data directory |
| Good for | Moving data, upgrades, selective restores | Fast full copies of a volume |

Most teams keep logical backups as their main safety net and use volume archives for quick copies of a whole environment.

## Logical backups with pg_dump

`pg_dump` is in the PostgreSQL image, so you run it inside the container with `docker exec` and send its output to a file on the host:

```bash
docker exec db pg_dump -U shop -d shop -Fc > shop.dump
```

`-Fc` writes PostgreSQL's custom archive format, which is compressed and lets you restore single tables. Without `-Fc` you get a plain SQL file. Note that there is no `-t` flag on `docker exec` here: a terminal would change the bytes of a binary dump. `pg_dumpall` backs up every database plus roles, as plain SQL.

To restore, create an empty database and feed the file back in. The `-i` flag keeps standard input open so the file can flow into the container:

```bash
docker exec -i db pg_restore -U shop -d shop < shop.dump    # custom format
docker exec -i db psql -U shop -d shop < shop.sql           # plain SQL
```

`pg_dump` takes a consistent snapshot while the database keeps running, so you don't need downtime.

## Volume backups with a helper container

A volume has no command line of its own, but any container can mount it. A small, throwaway container mounts the volume read-only, mounts a host folder, and writes a tar archive:

```bash
docker compose stop db
docker run --rm -v shop_db-data:/data:ro -v "$PWD":/backup alpine \
  tar czf /backup/db-data.tgz -C /data .
docker compose start db
```

**Stop the database first.** Copying files while PostgreSQL writes to them can give you an archive that does not start, because the files were captured at different moments. Stopping makes the copy consistent. Compose names volumes `<project>_<volume>`, so check the exact name with `docker volume ls`.

To restore, create a new volume and unpack the archive into it with the same kind of helper container:

```bash
docker volume create db-restored
docker run --rm -v db-restored:/data -v "$PWD":/backup:ro alpine \
  tar xzf /backup/db-data.tgz -C /data
```

Then start a database container on `db-restored` with the same image tag.

## Moving data between hosts

- **Database data:** take a `pg_dump` on the old host, copy the file, restore it on the new one. This also works across major versions, which makes it the standard upgrade path. A volume tarball can be copied too, as long as the image version matches.
- **Images:** when a host cannot reach your registry, `docker save -o app.tar my-app:1.4` writes an image with all its layers to a file, and `docker load -i app.tar` loads it on the other host. With a registry available, push and pull is simpler.

## A backup you never restored is a hope

A backup can fail silently: the wrong database, an empty file, a missing permission, an archive taken while the database was writing. The only proof is a **restore test**: restore into a fresh database or volume, start it and count the rows you expect. Do it on a schedule, not only once.

Two more habits finish the job:

- **Keep copies off the host.** A backup on the same disk dies with the disk. Copy it to object storage or another machine.
- **Run backups on a schedule** with cron, a systemd timer or your platform's scheduler, and keep several generations so a bad backup does not overwrite the last good one.

## Try it

1. Start a database and add a row:
   ```bash
   docker run -d --name pg -e POSTGRES_PASSWORD=example -v pgdata:/var/lib/postgresql postgres:18
   docker exec pg pg_isready    # repeat until it prints "accepting connections"
   docker exec pg psql -U postgres -c "CREATE TABLE t(x int); INSERT INTO t VALUES (42);"
   ```
2. Back it up: `docker exec pg pg_dump -U postgres -Fc postgres > pg.dump`.
3. Destroy it: `docker rm -f pg && docker volume rm pgdata`.
4. Start a fresh `pg` with the same command as step 1, wait for it, then restore with `docker exec -i pg pg_restore -U postgres -d postgres < pg.dump` and check with `docker exec pg psql -U postgres -c "SELECT * FROM t"`. You see `42`.
5. Clean up: `docker rm -f pg && docker volume rm pgdata && rm pg.dump`.

## Common mistakes

- Using `docker exec -it` for a dump. The terminal flag can corrupt binary output; use no flags to dump and `-i` to restore.
- Archiving a volume while the database is running and finding later that the copy does not start.
- Keeping the only backup on the same host as the database.
- Never testing a restore, and discovering the backup is empty on the day you need it.

## Key terms

- **Logical backup**: a dump of the data as SQL or an archive, made by `pg_dump`; portable across hosts and versions.
- **Volume backup**: a tar archive of a volume's raw files, made by a helper container while the database is stopped.
- **`pg_restore`**: restores a custom-format dump; plain SQL dumps go through `psql`.
- **`docker save` / `docker load`**: write an image to a tar file and load it on another host.
- **Restore test**: restoring a backup into a fresh database to prove that it works.
