#!/usr/bin/env bash
# Optional one-time, pinned public downloads. Run from the repository root.
set -euo pipefail
mkdir -p inputs/models
cd inputs/models
tmp=$(mktemp -d .setup-XXXXXX)
trap 'rm -rf "$tmp"' EXIT
fetch_model() {
    local name=$1 expected=$2
    if [[ -f $name ]]; then
        printf '%s  %s\n' "$expected" "$name" | sha256sum --check
        return
    fi
    curl --fail --location --retry 2 "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$name" -o "$tmp/$name"
    printf '%s  %s\n' "$expected" "$tmp/$name" | sha256sum --check
    mv -n "$tmp/$name" "$name"
}
fetch_model kokoro-v1.0.onnx 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
fetch_model voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
