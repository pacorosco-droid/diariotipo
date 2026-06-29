#!/bin/bash
set -e
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "No encuentro python3. Instala Python 3 desde https://www.python.org/downloads/macos/ o con Homebrew."
  read -p "Pulsa Enter para salir..."
  exit 1
fi

python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

echo ""
echo "Dependencias instaladas. Ahora abre ABRIR_APP_MAC.command"
read -p "Pulsa Enter para cerrar..."
