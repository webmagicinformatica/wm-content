# Lab: Write a script that reports on your server

**Goal**

You will write `report.sh`, a small bash script that prints your server's name, the date, the uptime and how full the disk is, and saves the same report to a file whose name holds the date. You will run it with `./report.sh` and then by name from any folder, the way real admin tools run.

**Where and cost**

- **Environment:** your Ubuntu server `web01`, running in Multipass on your computer. All the work is in its terminal.
- **Time:** about 12 minutes.
- **Cost:** free. Multipass and the Ubuntu image cost nothing; the server only uses your computer's memory and disk.

**Before you start**

- Complete the networking labs first: you need `web01` running, with `ssh web01` working from your computer.
- If `web01` is stopped, start it from your computer with `multipass start web01`. If `ssh web01` stops working after a restart, the address may have changed: check it with `multipass info web01` and update the `HostName` line in `~/.ssh/config`.
- You will edit with `nano`. Save with **Ctrl+O** then **Enter**, and exit with **Ctrl+X**.

## Connect and make a folder for your scripts

1. From your computer, connect to the server. Either command works:

   ```bash
   ssh web01
   ```

   or `multipass shell web01`. Your prompt changes to `ubuntu@web01:~$`.
2. Create a `bin` folder in your home folder and move into it:

   ```bash
   mkdir -p ~/bin
   cd ~/bin
   ```

   The commands print nothing. `pwd` now shows `/home/ubuntu/bin`.

## Write the script

1. Open a new file:

   ```bash
   nano report.sh
   ```

2. Type or paste this script, then save and exit:

   ```bash
   #!/usr/bin/env bash
   # report.sh: print a short report on this server and save a copy.

   host=$(hostname)
   today=$(date +%F)
   up=$(uptime -p)
   disk=$(df -h --output=pcent / | tail -n 1 | tr -d ' ')

   outdir="$HOME/reports"
   outfile="$outdir/report-$today.txt"
   mkdir -p "$outdir"

   echo "Report for $host on $today" > "$outfile"
   echo "Uptime: $up" >> "$outfile"
   echo "Disk used on /: $disk" >> "$outfile"

   cat "$outfile"
   echo "Saved to $outfile"
   ```

   What each part does:
   - The first line is the shebang, and the second is a comment.
   - Each `$(...)` runs a command and stores its output in a variable. `date +%F` gives the date as year-month-day, such as `2026-12-19`. `uptime -p` gives a readable uptime. `df -h --output=pcent /` prints a heading and the percentage used of the root filesystem; `tail -n 1` keeps the last line and `tr -d ' '` deletes its spaces.
   - `outfile` joins fixed text and the date into one file name.
   - `>` creates the file (or replaces it), and `>>` adds lines to the end.
   - Every variable is in double quotes.
3. Check the file with `cat report.sh`. The first line must be exactly `#!/usr/bin/env bash`, with nothing before it.

## Run it two ways

1. Try to run it from this folder:

   ```bash
   ./report.sh
   ```

   You see `Permission denied`, because the file is not executable yet.
2. Add the execute permission and run it again:

   ```bash
   chmod +x report.sh
   ls -l report.sh
   ./report.sh
   ```

   `ls -l` shows an `x` in the permissions, such as `-rwxrwxr-x`. The script prints three report lines, for example `Report for web01 on 2026-12-19`, `Uptime: up 25 minutes` and `Disk used on /: 22%`, and then `Saved to /home/ubuntu/reports/report-2026-12-19.txt`. Your date, uptime and percentage will differ.
3. Run it with bash too:

   ```bash
   bash report.sh
   ```

   The output is the same. This form does not need the execute permission.

## Run it by name from any folder

1. Move to another folder and try the name alone:

   ```bash
   cd /tmp
   report.sh
   ```

   You see `report.sh: command not found`. The shell only searches the folders on your PATH, and `~/bin` is not there yet.
2. Ubuntu's default `~/.profile` adds `~/bin` to the PATH at login, but only if the folder existed when you logged in. You created it a moment ago, so either log out with `exit` and connect again, or reload the file in this session:

   ```bash
   source ~/.profile
   ```

3. Check, and run the script by name:

   ```bash
   echo "$PATH"
   type report.sh
   report.sh
   ```

   `echo "$PATH"` now starts with `/home/ubuntu/bin`. `type` replies `report.sh is /home/ubuntu/bin/report.sh`. The report prints as before, even though you are in `/tmp`.
4. Go back home and look at the saved report:

   ```bash
   cd ~
   ls ~/reports
   cat ~/reports/report-$(date +%F).txt
   ```

   `ls` lists one file, `report-` followed by today's date and `.txt`. Running the script again on the same day replaces that file; tomorrow's run creates a new one.

**Check your work**

You are done when:

- `cd /tmp && report.sh` runs the script from a folder other than `~/bin`, and prints the report.
- `ls ~/reports` shows `report-<today's date>.txt`, and `cat` on it shows the three report lines.
- `head -n 1 ~/bin/report.sh` prints `#!/usr/bin/env bash`.

**Clean up**

Keep the script and the `~/reports` folder: the next lab improves `report.sh`. Leave the server with `exit`. You can leave `web01` running, or stop it from your computer with `multipass stop web01` and start it again before the next lab.
