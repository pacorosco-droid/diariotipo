#!/bin/bash
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "No encuentro python3. Instala Python 3 primero."
  read -p "Pulsa Enter para salir..."
  exit 1
fi

python3 - <<'PY'
import importlib.util, sys, subprocess
faltan = [m for m in ['nanoemoji','fontTools','picosvg','ufo2ft'] if importlib.util.find_spec(m) is None]
if faltan:
    print('Instalando dependencias que faltan:', ', '.join(faltan))
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
PY

python3 app.py
