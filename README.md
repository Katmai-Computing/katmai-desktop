# Katmai desktop (beta)

Try a quantum experiment on your own computer. Choose **Make it sing** to see and hear a simulated spin signal and explore how its pitch changes. Try a quantum coin or a Bell pair to see how repeated measurements compare. Everything works offline, with no account and no hardware, and your saved chats and results stay on your computer. If you have a Katmai board, choose **Connect a board** and Katmai identifies it over USB. The experiments in this version are simulated.

This page hosts the installers. The same downloads, with each step shown, are at [katmaicomputing.com/download](https://www.katmaicomputing.com/download).

## Download

| Computer | Installer |
| --- | --- |
| Mac with Apple silicon (M1 or later) | [Katmai-Mac-AppleSilicon.dmg](https://github.com/Katmai-Computing/katmai-desktop/releases/latest/download/Katmai-Mac-AppleSilicon.dmg) |
| Mac with an Intel processor | [Katmai-Mac-Intel.dmg](https://github.com/Katmai-Computing/katmai-desktop/releases/latest/download/Katmai-Mac-Intel.dmg) |
| Windows 10 or 11 (64-bit) | [Katmai-Windows-Setup.exe](https://github.com/Katmai-Computing/katmai-desktop/releases/latest/download/Katmai-Windows-Setup.exe) |
| Linux x64 | [Debian package](https://github.com/Katmai-Computing/katmai-desktop/releases/latest/download/Katmai-Linux-x64.deb) · [AppImage](https://github.com/Katmai-Computing/katmai-desktop/releases/latest/download/Katmai-Linux-x64.AppImage) |
| Linux arm64 | [Debian package](https://github.com/Katmai-Computing/katmai-desktop/releases/latest/download/Katmai-Linux-arm64.deb) · [AppImage](https://github.com/Katmai-Computing/katmai-desktop/releases/latest/download/Katmai-Linux-arm64.AppImage) |

Not sure which Mac you have? Open the Apple menu and choose **About This Mac**. If it lists a **Chip** such as Apple M1, M2, M3 or M4, choose Apple silicon. If it lists a **Processor** made by Intel, choose Intel.

## Install on a Mac

1. Open the downloaded `.dmg` file and drag **Katmai** into **Applications**.
2. Open **Katmai** from your Applications folder.
3. This beta is not yet notarized by Apple, so the first time macOS says it could not verify Katmai. Click **Done**. Then open **System Settings**, choose **Privacy & Security**, scroll down to the "Katmai was blocked" message and click **Open Anyway**. Confirm with **Open Anyway** and your password. After this, Katmai opens normally.

## Install on Windows

1. Run **Katmai-Windows-Setup.exe**.
2. This beta is not yet code signed, so Windows may show "Windows protected your PC". Click **More info**, then **Run anyway**.
3. Katmai installs for your account and opens. You can find it later in the Start menu.

## Install on Linux

On Debian, Ubuntu or Mint, the `.deb` is the easier choice. Use the arm64 file on an ARM computer.

```sh
sudo apt install ~/Downloads/Katmai-Linux-x64.deb
```

On other Linux systems, use the AppImage. Make it runnable, then open it.

```sh
chmod +x ~/Downloads/Katmai-Linux-x64.AppImage
~/Downloads/Katmai-Linux-x64.AppImage
```

## Use it from a terminal

Katmai includes a `katmai` command for a terminal or a coding agent. The Mac app and the Linux `.deb` place it in `~/.local/bin` the first time Katmai opens, when that name is free. Then run:

```sh
katmai run sing
katmai runs
```

On a Mac you can also [download the Katmai desktop launcher](https://github.com/Katmai-Computing/katmai-desktop/releases/tag/cli-v1.0.0) to open the app from a local shell or from Claude Code, Codex, or Grok.

## Updating

Katmai does not update itself yet. To get a new version, download the installer again and install it the same way. Your saved chats and settings stay.

If you have version 0.2.0 or older, its own update check stops at 0.2.0. Download the newest installer from this page instead.

## Checking the download (optional)

Each release includes `SHA256SUMS.txt`. On a Mac, run `shasum -a 256 Katmai-Mac-AppleSilicon.dmg`. On Linux, run `sha256sum Katmai-Linux-x64.deb`. On Windows, run `Get-FileHash Katmai-Windows-Setup.exe` in PowerShell. Compare the result with the file.

---

Made by [Katmai Computing](https://www.katmaicomputing.com). This repository only hosts the installers.
