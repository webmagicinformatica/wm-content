# Lab: Answer questions from a web server log

**Goal**

You will create a sample web server access log and answer real questions from it with text tools: how many requests and errors there were, which three client addresses sent the most requests, and which paths failed with a server error. You will save the answers in a short report.

**Where and cost**

- **Environment:** your GitHub Codespace (Blank template), in the browser. All the work is in the terminal.
- **Time:** about 15 minutes.
- **Cost:** free on a personal GitHub account, within the Codespaces free monthly usage. Stop the Codespace when you finish. For the current free usage, check the GitHub Codespaces billing documentation.

**Before you start**

- Continue in your Codespace from the previous lab. You need the `~/shop/logs` folder.
- The log uses the standard access log layout. Separated by spaces, field 1 is the client address, field 7 is the path and field 9 is the status code.

## Create the sample log

1. Go to the logs folder: `cd ~/shop/logs`.
2. Paste this whole block into the terminal and press Enter. It writes 20 lines into `access.log`:

   ```bash
   cat > access.log <<'EOF'
   203.0.113.10 - - [18/Dec/2026:09:00:01 +0000] "GET / HTTP/1.1" 200 5120 "-" "Mozilla/5.0"
   198.51.100.7 - - [18/Dec/2026:09:00:04 +0000] "GET /products HTTP/1.1" 200 8432 "-" "Mozilla/5.0"
   203.0.113.10 - - [18/Dec/2026:09:00:09 +0000] "GET /images/logo.png HTTP/1.1" 200 2310 "-" "Mozilla/5.0"
   192.0.2.44 - - [18/Dec/2026:09:01:15 +0000] "GET /old-page HTTP/1.1" 404 512 "-" "curl/8.5.0"
   203.0.113.25 - - [18/Dec/2026:09:01:20 +0000] "GET / HTTP/1.1" 200 5120 "-" "Mozilla/5.0"
   198.51.100.7 - - [18/Dec/2026:09:02:02 +0000] "POST /cart HTTP/1.1" 200 1024 "-" "Mozilla/5.0"
   203.0.113.10 - - [18/Dec/2026:09:02:30 +0000] "POST /checkout HTTP/1.1" 500 734 "-" "Mozilla/5.0"
   192.0.2.44 - - [18/Dec/2026:09:03:11 +0000] "GET /wp-login.php HTTP/1.1" 404 512 "-" "curl/8.5.0"
   198.51.100.7 - - [18/Dec/2026:09:03:45 +0000] "GET /products HTTP/1.1" 304 0 "-" "Mozilla/5.0"
   203.0.113.10 - - [18/Dec/2026:09:04:05 +0000] "POST /checkout HTTP/1.1" 500 734 "-" "Mozilla/5.0"
   198.51.100.23 - - [18/Dec/2026:09:04:40 +0000] "GET / HTTP/1.1" 200 5120 "-" "Mozilla/5.0"
   192.0.2.44 - - [18/Dec/2026:09:05:02 +0000] "GET /admin HTTP/1.1" 404 512 "-" "curl/8.5.0"
   203.0.113.25 - - [18/Dec/2026:09:05:30 +0000] "GET /products HTTP/1.1" 200 8432 "-" "Mozilla/5.0"
   198.51.100.7 - - [18/Dec/2026:09:06:12 +0000] "GET /api/orders HTTP/1.1" 500 698 "-" "Mozilla/5.0"
   203.0.113.10 - - [18/Dec/2026:09:06:50 +0000] "GET /products HTTP/1.1" 200 8432 "-" "Mozilla/5.0"
   192.0.2.44 - - [18/Dec/2026:09:07:21 +0000] "GET / HTTP/1.1" 200 5120 "-" "curl/8.5.0"
   198.51.100.7 - - [18/Dec/2026:09:08:03 +0000] "GET /images/logo.png HTTP/1.1" 304 0 "-" "Mozilla/5.0"
   203.0.113.25 - - [18/Dec/2026:09:08:44 +0000] "POST /cart HTTP/1.1" 200 1024 "-" "Mozilla/5.0"
   198.51.100.23 - - [18/Dec/2026:09:09:10 +0000] "GET /products HTTP/1.1" 200 8432 "-" "Mozilla/5.0"
   203.0.113.10 - - [18/Dec/2026:09:09:58 +0000] "GET / HTTP/1.1" 200 5120 "-" "Mozilla/5.0"
   EOF
   ```

   The command prints nothing. `wc -l access.log` prints `20 access.log`. If you get a different number, delete the file with `rm access.log` and paste the block again.

## Count requests and errors

1. Count all requests. Each line is one request:

   ```bash
   wc -l < access.log
   ```

   You see `20`.
2. Count the "not found" errors, status 404, with `grep -c`:

   ```bash
   grep -c ' 404 ' access.log
   ```

   You see `3`. The spaces around `404` stop a match on a size or time that contains those digits.
3. See which requests they were: `grep ' 404 ' access.log`. All three come from `192.0.2.44`, asking for `/old-page`, `/wp-login.php` and `/admin`. That looks like someone probing for weak spots.
4. Start the report:

   ```bash
   echo "Requests: $(wc -l < access.log)" > report.txt
   echo "Not found (404): $(grep -c ' 404 ' access.log)" >> report.txt
   ```

   `$( )` runs a command and puts its output into the line. The first line uses `>` to start a new file; the second uses `>>` to add to it.

## Find the top client addresses

Build the pipeline one step at a time, and press Enter after each one to see what changed.

1. Keep only the first field, the address:

   ```bash
   cut -d' ' -f1 access.log
   ```

   You see 20 addresses, one per line, in log order.
2. Sort them and count each one:

   ```bash
   cut -d' ' -f1 access.log | sort | uniq -c
   ```

   Each address now appears once, with a count in front.
3. Put the biggest count first and keep the top three:

   ```bash
   cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -3
   ```

   You see `6 203.0.113.10`, then `5 198.51.100.7`, then `4 192.0.2.44`.
4. Add them to the report:

   ```bash
   echo "Top three addresses:" >> report.txt
   cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -3 >> report.txt
   ```

## Find failing paths and mask the addresses

1. Use awk to print the path, field 7, of every request with status 500 in field 9:

   ```bash
   awk '$9 == 500 {print $7}' access.log
   ```

   You see three lines: `/checkout` twice and `/api/orders` once.
2. Add the server errors and each failing path once to the report. `sort -u` sorts and removes repeated lines:

   ```bash
   echo "Server errors (500): $(awk '$9 == 500' access.log | wc -l)" >> report.txt
   echo "Paths with a 500 status:" >> report.txt
   awk '$9 == 500 {print $7}' access.log | sort -u >> report.txt
   ```

3. Before sharing a log, you may need to hide the full addresses. Replace the last number of each address with `x`:

   ```bash
   sed -E 's/^([0-9]+\.[0-9]+\.[0-9]+)\.[0-9]+/\1.x/' access.log | head -3
   ```

   The lines start with `203.0.113.x` and `198.51.100.x`. The pattern keeps the first three numbers (`\1`) and replaces the last one. sed only prints the result: `head -3 access.log` shows the original file is unchanged.

**Check your work**

Run `cat report.txt`. You should see:

```text
Requests: 20
Not found (404): 3
Top three addresses:
      6 203.0.113.10
      5 198.51.100.7
      4 192.0.2.44
Server errors (500): 3
Paths with a 500 status:
/api/orders
/checkout
```

If a line is missing or appears twice, delete the report with `rm report.txt` and repeat the `echo` and `>>` steps.

**Clean up**

Nothing to clean up: keep `access.log` and `report.txt` in `~/shop/logs` for later labs. If you are taking a break, stop the Codespace (Command Palette, `Codespaces: Stop Current Codespace`).
