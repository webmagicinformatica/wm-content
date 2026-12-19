# Why Linux runs the cloud, and how to get a terminal

You rent a server from a cloud provider, start a container, or push code and watch an automated build run. In each case there is a good chance the machine doing the work runs Linux. You rarely see it, but it is there. Like the engine under the bonnet of most cars on the road, Linux is out of sight, yet almost everything runs on it. To work with servers, containers or build pipelines, you need to be comfortable in a Linux terminal. The good news is that you can open one in a few minutes, for free.

## What Linux is

Strictly speaking, **Linux** is a **kernel**: the core program that talks to the hardware, runs other programs and shares out memory, disk and network between them. A kernel on its own is not very useful, so it is packaged with many other tools: a shell to type commands into, utilities like `ls` and `cp`, a package manager to install software, and system services. That whole bundle is what most people mean when they say "Linux".

Linux is **free and open source**. Anyone can read the source code, change it and share it, under the GNU General Public License. Companies and volunteers around the world work on it together, and nobody has to pay a licence fee to run it on one server or on ten thousand.

## Where Linux runs

- **Cloud servers.** Most virtual machines rented from cloud providers run a Linux distribution such as Ubuntu, Debian or Red Hat Enterprise Linux.
- **Containers.** Container images are built on small Linux systems, and containers use the Linux kernel of the machine they run on.
- **Phones.** Android is built on the Linux kernel.
- **Routers and devices.** Home routers, smart TVs and many small devices run a cut-down Linux.
- **CI runners.** The machines that build and test code in automated pipelines are very often Linux virtual machines or containers.

Why so popular? It costs nothing to license, it runs well without a desktop, it is easy to automate from the command line, and you can change it to suit your needs.

## Three ways to get a terminal

You do not need to replace the operating system on your laptop. Pick one of these:

| Option | What it is | Good for |
|---|---|---|
| GitHub Codespaces | A Linux container that runs in the cloud and opens in your browser | Starting in minutes on any computer, nothing to install |
| A local virtual machine | A full Linux system running inside your computer, using a tool such as VirtualBox, UTM or Multipass | A real server of your own to practise on |
| WSL on Windows | Windows Subsystem for Linux: a Linux distribution running alongside Windows | Windows users who want Linux tools next to their normal apps |

With a Codespace, you sign in to GitHub, create a Codespace and open its terminal. With WSL, you run `wsl --install` in an administrator PowerShell window, restart, and open the Ubuntu app it installs. A virtual machine needs a little more set-up, but behaves exactly like a server.

Free usage limits and system requirements change, so check each product's own documentation before you choose.

## Reading the prompt

When the terminal opens, you see a **prompt**: text that means "I am ready for a command". A common layout is:

```text
asha@devbox:~/projects$
```

| Part | Meaning |
|---|---|
| `asha` | The user you are logged in as |
| `devbox` | The host name of the machine |
| `~/projects` | The current folder; `~` is short for your home folder |
| `$` | You are a normal user |

If the prompt ends in `#`, you are working as **root**, the administrator account that can change anything on the system. Take extra care with every command you type at a `#` prompt.

Prompts can be customised, so yours may look different. Some show only the folder, and some add colours or extra information. The last character is still the most useful clue: `$` for a normal user, `#` for root.

## Worked example: your first four checks

On any Linux machine you have just reached, these four commands tell you where you are:

```bash
$ whoami
asha
$ hostname
devbox
$ cat /etc/os-release
PRETTY_NAME="Ubuntu 24.04.1 LTS"
NAME="Ubuntu"
VERSION_ID="24.04"
...
$ uname -r
6.8.0-45-generic
```

- `whoami` prints your user name.
- `hostname` prints the machine's name.
- `cat /etc/os-release` prints a small file that names the distribution and its version.
- `uname -r` prints the version of the running kernel.

The values on your machine will be different. In a container such as a Codespace, `uname -r` shows the kernel of the host machine underneath, because containers share it.

## Try it

1. Open a terminal in a Codespace, a virtual machine or WSL.
2. Read your prompt. Name the user, the host and the current folder, and check whether it ends in `$` or `#`.
3. Run each command and read the answer:

   ```bash
   whoami
   hostname
   cat /etc/os-release
   uname -r
   ```

4. Compare `NAME` and `VERSION` from `/etc/os-release` with the kernel version from `uname -r`. They are different numbers, because the distribution and the kernel are released separately.

Nothing was created, so there is nothing to clean up.

## Common mistakes

- Thinking Linux is only for desktops or experts. Most of it runs on servers that nobody sits in front of.
- Typing the `$` from an example. The prompt is shown in examples only to mark a command; type what follows it.
- Working at a `#` prompt by habit. Use a normal user and raise your rights only when a task needs them.
- Expecting your prompt to look exactly like an example. Prompts can be customised; read the parts you see.
- Mixing up the distribution version and the kernel version. `/etc/os-release` gives one, `uname -r` the other.

## Key terms

- **Kernel**: the core of the operating system that manages hardware, programs and memory.
- **Distribution**: the kernel packaged with tools, a package manager and default settings, such as Ubuntu.
- **Terminal**: the window where you type commands and read their output.
- **Prompt**: the text the shell shows when it is ready for a command.
- **Root**: the administrator account; its prompt usually ends in `#`.
- **WSL**: Windows Subsystem for Linux, a way to run a Linux distribution on Windows.
