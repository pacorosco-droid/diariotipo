#!/bin/bash
cd "$(dirname "$0")"
xattr -dr com.apple.quarantine . 2>/dev/null || true
chmod +x *.command
printf "Bloqueo quitado y permisos aplicados.\nYa puedes abrir ABRIR_APP_MAC.command\n"
read -p "Pulsa Enter para cerrar..."
