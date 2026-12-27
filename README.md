# ВАШ ДРУГ ТУПОЙ

Мультсериал про Витю, самопровозглашённого гения: 5 вертикальных серий и локальный сайт.

## Запуск
- Windows: двойной клик по `start.bat`
- macOS / Linux: `./start.sh`

Откройте серию, вставьте Fish Audio API Key и нажмите «Сгенерировать озвучку».
Других ключей, моделей и сервисов не нужно. Blender и Python для использования не нужны.

## Как устроено
| Что | Где |
|---|---|
| Персонажи, скелеты, IK, мимика | `studio/characters.py` |
| Декорации и реквизит | `studio/sets.py`, `studio/props.py` |
| Сценарии и постановка серий | `studio/episodes.py` |
| Рендер мастер-видео (Skia) | `studio/render.py` |
| Экспорт `.blend` (арматуры, ключи) | `studio/blender_export.py` |
| Сборка после озвучки (FFmpeg) | `src/lib/assemble.ts` |
| Fish Audio | `src/lib/fish.ts` |

Сайт и сервер — Next.js (TypeScript). Мультфильм создаётся на Python, готовые мастер-видео уже лежат в `assets/`.
Финальные кадры рисует векторный рендер Skia; `.blend` содержат те же сцены для редактирования в Blender 4.2+.

## Пересобрать анимацию (только если меняете серии)
```
pip install bpy==4.2.0 skia-python numpy
python3 studio/sfx.py
python3 studio/render.py video
python3 studio/blender_export.py
node --experimental-strip-types scripts/build-previews.mjs
```

## Ключ
Ключ передаётся только локальному серверу, живёт в памяти до конца озвучки, не пишется в логи, базу, файлы и ZIP.
Голоса — из публичной библиотеки Fish Audio; ID указаны в `studio/characters.py`.
