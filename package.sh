#!/usr/bin/env bash

cd "$(dirname "$0")"

zip -r ciraim-$(date +"%Y-%m-%d-%H-%M-%S") . \
  -x ".git/*" "*/__pycache__/*" ".venv/*" ".uv/*" "*.zip" "server/*"