# Lab: Create users and a team group

**Goal**

You will create a group `webteam` and two users, `asha` and `ravi`, add both to the group, switch to `asha` to see the system from her side, and give `ravi` one narrow sudo rule in `/etc/sudoers.d`, checked with `visudo` before it can do any harm.

**Where and cost**

- **Environment:** your GitHub Codespace (Blank template), in the browser. All the work is in the terminal. You are the user `codespace`, and you can use `sudo` without a password.
- **Time:** about 12 minutes.
- **Cost:** free on a personal GitHub account, within the Codespaces free monthly usage. Stop the Codespace when you finish. For the current free usage, check the GitHub Codespaces billing documentation.

**Before you start**

- Continue in your Codespace from the previous lab. To open it again, go to `https://github.com/codespaces` and click its name. If no terminal is open, use **Terminal > New Terminal**.
- The users you create here exist only inside your Codespace. The clean-up in **Lab: Set up a shared team folder** removes them.
- Your user and group numbers (UIDs and GIDs) will differ from anyone else's. Compare names, not numbers.

## Create the group and the users

1. Create the group:

   ```bash
   sudo groupadd webteam
   ```

   It prints nothing. If it says the group already exists, carry on.
2. Create the two users, each with a home folder (`-m`) and bash as the login shell (`-s`):

   ```bash
   sudo useradd -m -s /bin/bash asha
   sudo useradd -m -s /bin/bash ravi
   ```

   On Ubuntu you could also use `sudo adduser asha`, a friendlier script that asks for a password and details. `useradd` works on every distribution and asks nothing, which suits a lab.
3. Check the new lines in `/etc/passwd`:

   ```bash
   getent passwd asha ravi
   ```

   You see two lines such as `asha:x:1001:1001::/home/asha:/bin/bash`: the name, `x` (the password hash lives in `/etc/shadow`), the UID, the primary group ID, an empty comment, the home folder and the shell.
4. Look at their password entries:

   ```bash
   sudo grep -E '^(asha|ravi):' /etc/shadow
   ```

   The second field is `!` for both. That means **no usable password**: nobody can log in as them with a password until you run `sudo passwd asha`. You don't need one in these labs, because you will switch to them with `sudo`.

## Add both users to the team

1. Look at Asha's groups before the change:

   ```bash
   id asha
   ```

   `groups=` lists only `asha`, her private primary group.
2. Add both users to `webteam`. Remember the `-a` (append): without it, `-G` would replace all their other supplementary groups.

   ```bash
   sudo usermod -aG webteam asha
   sudo usermod -aG webteam ravi
   ```

3. Check the result from both sides:

   ```bash
   id asha
   id ravi
   getent group webteam
   ```

   Each `id` line now ends with `webteam` in `groups=`. `getent group` prints a line such as `webteam:x:1003:asha,ravi`: the members are listed after the last colon.

## Switch to asha and look around

1. Start a login shell as `asha`:

   ```bash
   sudo su - asha
   ```

   The prompt changes to show `asha`. `sudo` runs `su` as root, and `su - asha` starts a login shell as Asha, as if she had logged in. Root doesn't need Asha's password, and your `codespace` user can use `sudo` without one. On an ordinary Ubuntu server, `sudo -iu asha` does the same job; in a Codespace it is refused, because your sudo rule only lets you run commands as root.
2. Run these as Asha:

   ```bash
   whoami
   pwd
   id
   ```

   `whoami` prints `asha`, `pwd` prints `/home/asha`, and `id` lists `asha` and `webteam`.
3. Ask what Asha may run with sudo: `sudo -l`. sudo asks `[sudo] password for asha:`. She has no password, so nothing you type will work. Press **Ctrl+C** to cancel. Asha has no sudo rights, and that is correct for her.
4. Type `exit` to return to `codespace`. Run `whoami` to make sure: it prints `codespace`.

## Give ravi one sudo rule

Ravi looks after updates, so he may run `apt update` as root, and nothing else. A syntax error in a sudo rule can stop `sudo` working for everyone, and in a Codespace you have no root password to fall back on. So write the rule in your home folder first, check it, and only then install it.

1. Write the rule to a file:

   ```bash
   echo 'ravi ALL=(root) /usr/bin/apt update' > ~/ravi.sudoers
   ```

   Read it as: user `ravi`, on all hosts, as `root`, may run exactly `/usr/bin/apt update`.
2. Check the syntax:

   ```bash
   sudo visudo -cf ~/ravi.sudoers
   ```

   You see `/home/codespace/ravi.sudoers: parsed OK`. If you see an error with a line number instead, fix the file and check again.
3. Install it into `/etc/sudoers.d` owned by root with mode `440` (read-only), then remove your draft:

   ```bash
   sudo install -m 440 ~/ravi.sudoers /etc/sudoers.d/ravi
   rm ~/ravi.sudoers
   ls -l /etc/sudoers.d/ravi
   ```

   `ls -l` shows `-r--r----- 1 root root`. The file name has no dot on purpose: sudo skips files in that folder whose names contain a dot.
4. Check every sudo file at once:

   ```bash
   sudo visudo -c
   ```

   Each file is listed with `parsed OK`, including `/etc/sudoers.d/ravi`.
5. Show Ravi's rights:

   ```bash
   sudo -l -U ravi
   ```

   The output ends with `User ravi may run the following commands` and the line `(root) /usr/bin/apt update`. Compare `sudo -l -U asha`, which says `User asha is not allowed to run sudo`.

Ravi has no password yet, so he can't actually use his rule until an admin sets one with `sudo passwd ravi`. That's fine here: the point is the rule itself.

**Check your work**

- `getent group webteam` ends with `asha,ravi`.
- `sudo -l -U ravi` shows `(root) /usr/bin/apt update`.
- `sudo visudo -c` reports `parsed OK` for every file.

**Clean up**

Keep the users, the group and Ravi's sudo rule: the next lab uses them. If you are taking a break, stop the Codespace: open the Command Palette with **Ctrl+Shift+P** (**Cmd+Shift+P** on macOS), type `Codespaces: Stop Current Codespace` and press Enter.
