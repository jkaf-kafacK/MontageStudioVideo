#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if [ ! -x ".venv/bin/python" ]; then
  # Python 3.12 : la version testée (tests, versions figées). « python3.12 » d'abord, sinon « python3 » s'il est en 3.12.
  PY=""
  for c in python3.12 python3; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) else 1)"; then
      PY="$c"; break
    fi
  done
  if [ -z "$PY" ]; then
    echo "Python 3.12 est introuvable. Installe-le (python.org, Homebrew : brew install python@3.12), puis relance ce script."
    exit 1
  fi
  echo "Première installation, cela prend quelques minutes..."
  "$PY" -m venv .venv
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install -r requirements.txt
  .venv/bin/python -m pip install --no-deps -r overrides.txt
fi
.venv/bin/python app.py
