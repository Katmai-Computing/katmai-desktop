"""Verify immutable review binaries and exercise native installation on a fresh runner."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import plistlib
import re
import struct
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request


REPO = "Katmai-Computing/katmai-desktop"
MANIFEST = Path(__file__).with_name("candidate-0.1.5.json")
TARGETS = {
    "mac": ["Katmai-Mac-Intel.dmg"],
    "windows": ["Katmai-Windows-Setup.exe"],
    "linux": ["Katmai-Linux-x64.deb", "Katmai-Linux-x64.AppImage"],
}
SUCCESS = "PASS: first launch, beta help, offline course, spin lab, setup walkthrough and MCP with a USB fixture"


def require(value, message):
    if not value:
        raise RuntimeError(message)


def run(*args, **kwargs):
    return subprocess.run([os.fspath(a) for a in args], check=True, timeout=kwargs.pop("timeout", 150), **kwargs)


def output(*args):
    return run(*args, capture_output=True, text=True).stdout.strip()


def sha256(file):
    result = hashlib.sha256()
    with file.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def verify(file, pin):
    require(file.is_file() and file.stat().st_size == pin["bytes"] and sha256(file) == pin["sha256"],
            "Unexpected size or SHA-256 for " + file.name)


def download(manifest, names, dest):
    dest.mkdir(exist_ok=False)
    class PinnedOrigin(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            raise RuntimeError("Unexpected redirect from the release CDN.")

    client = urllib.request.build_opener(PinnedOrigin())
    for index, name in enumerate(names):
        pin = manifest["files"][name]
        link = os.environ.pop(("KATMAI_REVIEW_PRIMARY", "KATMAI_REVIEW_SECONDARY")[index], "")
        parts = urllib.parse.urlsplit(link)
        require(parts.scheme == "https" and parts.netloc == "release-assets.githubusercontent.com" and parts.query,
                "Refresh the temporary reviewer asset access for " + name)
        try:
            with client.open(link, timeout=90) as response, (dest / name).open("xb") as out:
                require(response.status == 200 and int(response.headers["Content-Length"]) == pin["bytes"],
                        "Unexpected draft asset length")
                size = 0
                for chunk in iter(lambda: response.read(1024 * 1024), b""):
                    size += len(chunk)
                    require(size <= pin["bytes"], "Asset exceeds its pinned size")
                    out.write(chunk)
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"Draft asset access returned HTTP {e.code}. Refresh access for {name}.") from None
        except (urllib.error.URLError, OSError):
            raise RuntimeError("Draft asset transfer did not complete for " + name) from None
        verify(dest / name, pin)
        print("Verified", name, pin["sha256"], flush=True)


def smoke(executable, work, linux=False):
    profile = Path(tempfile.mkdtemp(prefix="profile-", dir=work))
    args = (["xvfb-run", "-a"] if linux else []) + [str(executable), "--smoke-test", "--user-data-dir=" + str(profile)]
    # The candidate gets ordinary OS session settings only, including its native graphical display.
    clean = {k: v for k, v in os.environ.items() if not k.upper().startswith(("GH_", "GITHUB_", "ACTIONS_", "RUNNER_"))}
    result = subprocess.run(args, env=clean, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=140)
    log = result.stdout.decode("utf-8", "replace")
    stages = [s for s in ("Testing MCP in the desktop station", "Testing renderer restart and station cleanup", SUCCESS) if s in log]
    print("Smoke exit", result.returncode, "agent stages", stages, flush=True)
    if result.returncode or SUCCESS not in log or len(stages) != 3:
        # Report assertion context without exposing bearer URLs, credentials or connection strings.
        for line in log.splitlines():
            if re.search(r"error|assert|failed|sandbox|permission|no such file", line, re.I):
                print(re.sub(r"https?://\S+|[A-Za-z0-9_-]{24,}", "[redacted]", line[:280]))
        raise RuntimeError("Installed application did not complete all smoke stages.")
    print("PASS native application and agent smoke:", executable.name, flush=True)


def win(dest, work):
    appdir = work / "installed"
    installer = dest / TARGETS["windows"][0]
    # NSIS requires /D= as its final raw argument; do not quote its value.
    subprocess.run(f'"{installer}" /S /D={appdir}', executable=str(installer), check=True, timeout=150)
    app = appdir / "Katmai.exe"
    with app.open("rb") as stream:
        stream.seek(0x3c)
        offset, = struct.unpack("<I", stream.read(4))
        stream.seek(offset)
        require(stream.read(6) == b"PE\x00\x00\x64\x86", "Expected Intel/AMD x64 Windows executable")
    ps = "$ErrorActionPreference='Stop'; (Get-Item -LiteralPath $env:KATMAI_TEST_EXE).VersionInfo.ProductVersion"
    version = run(
        "powershell", "-NoProfile", "-Command", ps, env={**os.environ, "KATMAI_TEST_EXE": str(app)},
        capture_output=True, text=True).stdout.strip()
    require(version in {"0.1.5", "0.1.5.0"}, "Unexpected installed Windows product version " + version)
    smoke(app, work)
    uninstaller, = appdir.glob("Uninstall*.exe")
    subprocess.run(f'"{uninstaller}" /S _?={appdir}', executable=str(uninstaller), check=True, timeout=150)
    require(not app.exists(), "Uninstaller left the application executable")


def mac(dest, work):
    mount = work / "disk"
    mount.mkdir()
    run("hdiutil", "attach", "-readonly", "-nobrowse", "-mountpoint", mount, dest / TARGETS["mac"][0])
    try:
        app = work / "Applications" / "Katmai.app"
        app.parent.mkdir()
        run("ditto", mount / "Katmai.app", app)
    finally:
        run("hdiutil", "detach", mount)
    with (app / "Contents/Info.plist").open("rb") as metadata:
        info = plistlib.load(metadata)
    require(info["CFBundleShortVersionString"] == "0.1.5" and info["CFBundleIdentifier"] == "com.katmaicomputing.katmai",
            "Unexpected Mac package version or bundle identifier")
    binary = app / "Contents/MacOS" / info["CFBundleExecutable"]
    require("x86_64" in output("lipo", "-archs", binary).split(), "Missing native Intel Mac executable")
    run("codesign", "--verify", "--deep", "--strict", app)
    smoke(binary, work)


def linux_test(dest, work):
    deb, image = [dest / name for name in TARGETS["linux"]]
    require(output("dpkg-deb", "-f", deb, "Version") == "0.1.5", "Unexpected Debian version")
    require(output("dpkg-deb", "-f", deb, "Architecture") == "amd64", "Unexpected Debian architecture")
    run("sudo", "apt-get", "install", "-y", "--no-install-recommends", deb, timeout=240)
    try:
        smoke(Path("/usr/bin/katmai"), work, linux=True)
    finally:
        run("sudo", "apt-get", "remove", "-y", "katmai")
    require(not Path("/usr/bin/katmai").exists(), "Package removal left installed launcher")
    image.chmod(0o755)
    require(subprocess.run(["unshare", "-Ur", "true"]).returncode == 0,
            "AppImage needs a runner that supports unprivileged user namespaces")
    smoke(image, work, linux=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("download", "install"))
    parser.add_argument("target", choices=TARGETS)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text())
    files = TARGETS[args.target]
    if args.phase == "download":
        download(manifest, files, args.directory)
        return
    require(not any(os.environ.get(k) for k in ("GH_TOKEN","GITHUB_TOKEN","KATMAI_REVIEW_PRIMARY","KATMAI_REVIEW_SECONDARY")), "Credential passed to installer step")
    require(platform.machine().lower() in {"amd64", "x86_64"}, "Expected a native Intel/AMD x64 runner")
    for name in files:
        verify(args.directory / name, manifest["files"][name])
    with tempfile.TemporaryDirectory(prefix="katmai-native-") as tmp:
        {"mac": mac, "windows": win, "linux": linux_test}[args.target](args.directory, Path(tmp))
    print("PASS exact candidate on", args.target, platform.machine(), flush=True)


if __name__ == "__main__":
    main()
