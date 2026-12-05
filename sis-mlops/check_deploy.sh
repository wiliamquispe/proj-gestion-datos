#!/usr/bin/env bash
# Verificación del servidor antes del primer entrenamiento (solo lectura).
set -euo pipefail
ok() { echo "✔ $1"; }; ko() { echo "✘ $1"; FAIL=1; }
FAIL=0
[[ -f .env ]] && ok ".env presente" || ko "falta .env"
[[ -d .venv ]] && ko ".venv copiada desde otra máquina" || ok "sin .venv"
command -v docker >/dev/null && ok "docker" || ko "docker no instalado"
docker network inspect plataforma >/dev/null 2>&1 && ok "red plataforma" || ko "falta red plataforma"
for p in 8010 5000 8080; do
  ss -tln | grep -q "127.0.0.1:$p " && echo "· puerto $p en uso" || ok "puerto $p libre"
done
exit $FAIL
