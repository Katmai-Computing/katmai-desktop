# Katmai desktop launcher for macOS

Install [Katmai Desktop](https://www.katmaicomputing.com/download) in Applications. Extract this launcher ZIP, open Terminal in the extracted folder, and run `sh install.sh`.

In a local shell on the same Mac, including the shell used by Claude Code, Codex or Grok, run:

```sh
"$HOME/.local/bin/<|>" desktop
```

In Claude Code, prefix the command with `!` to run it directly at the prompt. In Grok, run `grok wrap "$HOME/.local/bin/<|>" desktop` from Terminal.

If you already installed Kamti for hardware design, use the desktop command from the updated Kamti kit. To remove this standalone launcher, remove the `<|>` file in `~/.local/bin`.
