#!/usr/bin/env bash
# ВАШ ДРУГ ТУПОЙ — запуск одной командой (macOS / Linux): ./start.sh
set -e
cd "$(dirname "$0")"

node_ok() { command -v node >/dev/null 2>&1 && node -e 'process.exit(+process.versions.node.split(".")[0]>=22?0:1)'; }

if ! node_ok; then
  echo "Устанавливаю Node.js (может потребоваться пароль)…"
  if command -v brew >/dev/null 2>&1; then
    brew install node
  elif command -v apt-get >/dev/null 2>&1; then
    curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash - && sudo apt-get install -y nodejs
  elif command -v dnf >/dev/null 2>&1; then
    curl -fsSL https://rpm.nodesource.com/setup_22.x | sudo bash - && sudo dnf install -y nodejs
  fi
  node_ok || { echo "Не удалось. Установите Node.js 22+ с https://nodejs.org и запустите снова."; exit 1; }
fi

# База данных для локального использования не нужна.
export DATABASE_URL="${TOK_DATABASE_URL:-postgresql://no-database}"
export NEXT_TELEMETRY_DISABLED=1
PORT="${PORT:-3000}"

echo "[1/3] Зависимости (включая FFmpeg)…"
npm install --no-audit --no-fund
echo "[2/3] Сборка сайта…"
npm run build
echo "[3/3] Сайт: http://localhost:$PORT  (остановить — Ctrl+C)"
( sleep 3; (command -v open >/dev/null && open "http://localhost:$PORT") || (command -v xdg-open >/dev/null && xdg-open "http://localhost:$PORT") || true ) >/dev/null 2>&1 &
exec npx next start -H 127.0.0.1 -p "$PORT"
