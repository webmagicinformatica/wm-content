# Lab: Troubleshoot Copilot in your editor: status, logs, log levels and network checks

**Goal**

You practise the checks from the exam's troubleshooting objective in your own Codespace: read the Copilot status, find the Copilot log channels, raise the log level to see more detail, look for network and proxy problems, and know what to collect before you ask for help.

**Where and cost**

- **Environment:** GitHub Codespaces in your browser, on your fork of the sample app.
- **Time:** about 15 minutes.
- **Cost:** a couple of completions and one chat request (Copilot Free is enough), and some of your free monthly Codespaces usage.

**Before you start**

Open your sample app Codespace. You have watched **Audit logs, network settings and troubleshooting Copilot**.

## Start with the status

1. Select the **Copilot** icon in the Status Bar. The status dashboard shows whether Copilot is signed in and working, your allowance, and switches to turn completions on or off (for all files or for the current language).
2. Open `app/main.py`. Select the **Copilot** icon and turn off completions for **Python** (the option for the active file's language). Start typing a new function: no grey suggestion appears. Turn them back on and type again: suggestions return. "Copilot isn't suggesting anything" is often just this switch, a used-up allowance, or a file type with completions turned off.

## Find the logs

3. Open the Command Palette (`Ctrl+Shift+P`) and run **Output: Show Output Channels**. Choose **GitHub Copilot** (completions) and look at the newest lines. Then switch the drop-down at the top of the **Output** panel to **GitHub Copilot Chat** and look there too.
4. Send one chat request (for example `What does app/main.py do?`) and watch new lines appear in the **GitHub Copilot Chat** channel: the request, the model and the response status.

## More detail when you need it

5. Run **Developer: Set Log Level** from the Command Palette, choose **GitHub Copilot Chat** (and, for completions problems, **GitHub Copilot** or **GitHub**), and set it to **Trace**. Send another chat request: the channel now shows much more detail, including each step of the request.
6. Set the level back to **Info** (the same command). Trace logs are large and can include parts of your prompts: switch them on only while you reproduce a problem.

## Network checks

7. Copilot needs HTTPS access to GitHub and Copilot service addresses. In the Codespace terminal, check you can reach GitHub's API:

   ```bash
   curl -sS -o /dev/null -w "%{http_code}\n" https://api.github.com
   curl -sS -o /dev/null -w "%{http_code}\n" https://api.githubcopilot.com/_ping
   ```

   `200` from both means the network path to GitHub and to the Copilot service works. On a company laptop, errors such as `unable to get local issuer certificate` or `self signed certificate in certificate chain` point to a proxy that inspects traffic: the fix is to trust the company's certificate or configure the proxy (`http.proxy` in VS Code settings), not to turn certificate checks off.
8. Run **Developer: Chat Diagnostics** from the Command Palette (in some builds it's called **GitHub Copilot: Chat Diagnostics**; type `Chat Diagnostics` and pick what appears). Read the report: check the **Reachability** section for failed connection checks, and note the version details it lists.

## What to collect before asking for help

9. Write down what a support request or an administrator needs:
   - the editor and Copilot extension versions (from **Help** > **About** and the Extensions view),
   - the exact error and the time it happened (from the Output channel),
   - whether chat, completions or both fail, and in which files,
   - whether it happens on another network.
10. Run **Developer: Open Extension Logs Folder** to see where the log files live, in case you need to attach them. In a browser Codespace this may open the folder in a new window or do nothing; in desktop VS Code it opens your file manager. Check them for secrets or private code before you share them.

**Check your work**

You are done when all of these are true:

- You turned completions off and on from the Copilot status menu.
- You found the **GitHub Copilot** and **GitHub Copilot Chat** Output channels and saw a chat request in the log at **Trace** level.
- The log level is back to **Info**, and you've read the diagnostics report.

**Clean up**

Check that completions are on and the log level is **Info**. Stop the Codespace: **Code** > **Codespaces** > the `...` menu > **Stop codespace**.

**Troubleshooting**

- **The Output drop-down has no GitHub Copilot channel.** The extension hasn't started yet: open a code file and wait a few seconds, or check the extension is enabled in the **Extensions** view.
- **No Chat Diagnostics command appears.** Command names change between releases. Type `Copilot` in the Command Palette and look for a diagnostics or troubleshooting command.
- **`curl` fails inside the Codespace.** Codespaces normally has open outbound access; try again in a minute, or create a new Codespace.
