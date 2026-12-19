#!/usr/bin/env bash
set -euo pipefail

NAME=autonomy
IMAGE=docker.io/library/ubuntu:24.04

if ! distrobox list | grep -q "| $NAME "; then
    distrobox create --name "$NAME" --image "$IMAGE" --yes
fi

distrobox enter "$NAME" -- bash -c '
    sudo apt-get update &&
    sudo apt-get install -y build-essential cmake ninja-build gdb git \
        python3-venv clangd clang-format libeigen3-dev
'