@echo off
chcp 65001 >nul
cd /d "%~dp0"
title ВАШ ДРУГ ТУПОЙ

where node >nul 2>nul
if errorlevel 1 (
  echo Устанавливаю Node.js...
  winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
  set "PATH=%PATH%;%ProgramFiles%\nodejs"
)
where node >nul 2>nul
if errorlevel 1 (
  echo Не удалось найти Node.js. Установите его с https://nodejs.org и запустите start.bat снова.
  pause
  exit /b 1
)

rem База данных для локального использования не нужна.
set "DATABASE_URL=postgresql://no-database"
set "NEXT_TELEMETRY_DISABLED=1"

echo [1/3] Зависимости (включая FFmpeg)...
call npm install --no-audit --no-fund || goto :fail
echo [2/3] Сборка сайта...
call npm run build || goto :fail
echo [3/3] Сайт: http://localhost:3000  (остановить - закройте окно)
start "" cmd /c "timeout /t 4 >nul & start http://localhost:3000"
call npx next start -H 127.0.0.1 -p 3000
pause
exit /b 0

:fail
echo Произошла ошибка. Прочитайте сообщения выше.
pause
exit /b 1
