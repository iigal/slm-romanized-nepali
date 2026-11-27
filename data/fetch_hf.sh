#!/usr/bin/env bash
# Download the HF sentence-pair dataset at a pinned revision and verify its checksum.
# nirajandhakal/Devnagari-Romanized-Pair, licence apache-2.0 (dataset card, checked 2026-11-27).
set -euo pipefail
cd "$(dirname "$0")"
REV=e4a16f9fda4b3a6cc53a776e3dcad4111b4f7c9e
SHA=40cd01535a1f84442f41eadb64a3eb2c93b1bb4cfd9dcbf2abe26967eabdf3f5
mkdir -p hf
if [ ! -f hf/english_nepali.csv ]; then
  curl -fsSL -o hf/english_nepali.csv \
    "https://huggingface.co/datasets/nirajandhakal/Devnagari-Romanized-Pair/resolve/$REV/English-Nepali%20Text.csv"
fi
echo "$SHA  hf/english_nepali.csv" | shasum -a 256 -c -
