#!/bin/bash
# 一键启动 WhatsApp 系统 (Linux/Mac)
# Quick start WhatsApp system
# Usage: ./start.sh [account_name]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ -z "$1" ]; then
    python start_all.py
else
    python start_all.py --account "$1"
fi
