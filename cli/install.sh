#!/bin/sh
set -eu

if [ "$(uname -s)" != Darwin ]; then
  printf '%s\n' 'The Katmai desktop launcher requires macOS.' >&2
  exit 1
fi

source_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
bin_dir="$HOME/.local/bin"
launcher="$bin_dir/<|>"

mkdir -p "$bin_dir"
staged=$(mktemp "$bin_dir/.katmai-launcher.XXXXXX")
trap 'rm -f "$staged"' EXIT
install -m 755 "$source_dir/katmai-launcher" "$staged"

if [ -d "$launcher" ] || ! ln -h "$staged" "$launcher" 2>/dev/null; then
  if [ -L "$launcher" ] || [ ! -f "$launcher" ] || [ ! -x "$launcher" ] || ! cmp -s "$staged" "$launcher"; then
    printf 'Could not install at %s. Preserve any existing Kamti installation and update it through its original kit.\n' "$launcher" >&2
    exit 1
  fi
fi

printf '%s\n' 'Installed. Run: "$HOME/.local/bin/<|>" desktop'
