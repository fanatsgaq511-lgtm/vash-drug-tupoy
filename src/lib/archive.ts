// ZIP с исходниками серии. API-ключ сюда попасть не может: он нигде не сохраняется.
import { readdir, readFile, stat, writeFile, rename } from "node:fs/promises";
import path from "node:path";
import { zipSync, strToU8, type Zippable } from "fflate";
import type { Manifest } from "./assemble";
import { episodeDir, ROOT } from "./series";

const STORED = /\.(mp3|mp4|blend|jpg|png|ttf)$/i;

export async function buildArchive(manifest: Manifest, dir: string): Promise<string> {
  const target = path.join(dir, "project.zip");
  if (await stat(target).catch(() => null)) return target;
  const files: Zippable = {};
  const add = async (name: string, file: string) => {
    files[name] = [new Uint8Array(await readFile(file)), { level: STORED.test(file) ? 0 : 6 }];
  };
  const addDir = async (prefix: string, folder: string, filter: (n: string) => boolean = () => true) => {
    for (const name of await readdir(folder)) {
      const full = path.join(folder, name);
      if (filter(name) && (await stat(full)).isFile()) await add(`${prefix}/${name}`, full);
    }
  };
  const assets = episodeDir(manifest.id);
  await add("blender/scene.blend", path.join(assets, "scene.blend"));
  await add("blender/characters.blend", path.join(ROOT, "assets", "characters.blend"));
  await add("characters/models.jpg", path.join(ROOT, "public", "series", "models.jpg"));
  await add("animation/talk.mp4", path.join(assets, "talk.mp4"));
  await add("animation/quiet.mp4", path.join(assets, "quiet.mp4"));
  await add("animation/manifest.json", path.join(assets, "manifest.json"));
  await addDir("studio", path.join(ROOT, "studio"), (n) => n.endsWith(".py"));
  await addDir("assets/sfx", path.join(ROOT, "assets", "sfx"));
  await addDir("assets/fonts", path.join(ROOT, "assets", "fonts"));
  await addDir("audio", path.join(dir, "audio"));
  await add("audio/voices_full.mp3", path.join(dir, "voice.mp3"));
  await add("subtitles/subtitles.ass", path.join(dir, "subtitles.ass"));
  await add("subtitles/subtitles.srt", path.join(dir, "subtitles.srt"));
  await add("timings/timings.json", path.join(dir, "timings.json"));

  const name = (id: string) => manifest.cast.find((c) => c.id === id)?.name ?? id;
  const scenario = manifest.segments.map((s) => ({
    scene: s.index + 1,
    action: s.action,
    facialExpression: s.face,
    speaker: s.line ? name(s.line.speaker) : null,
    voiceId: s.line ? manifest.cast.find((c) => c.id === s.line!.speaker)?.voice : null,
    emotion: s.line?.emotion ?? null,
    text: s.line?.text ?? null,
  }));
  files["script/scenario.json"] = strToU8(JSON.stringify({ title: manifest.title, description: manifest.description, cast: manifest.cast, scenes: scenario }, null, 2));
  files["script/scenario.txt"] = strToU8(
    [`ВАШ ДРУГ ТУПОЙ — серия ${manifest.number}. ${manifest.title}`, ""]
      .concat(scenario.map((s) => `${s.scene}. [${s.action}]${s.text ? `\n   ${s.speaker} (${s.emotion}): ${s.text}` : ""}`))
      .join("\n"),
  );
  files["README.txt"] = strToU8(`Исходники серии «${manifest.title}».

blender/scene.blend       — сцена серии: арматуры, меши, ключи анимации, камера, маркеры реплик (Blender 4.2+).
blender/characters.blend  — модели героев с четырёх ракурсов.
studio/*.py               — исходники персонажей, ригов, декораций и сценариев.
animation/                — мастер-видео без субтитров (talk: с артикуляцией, quiet: рот закрыт).
audio/, subtitles/, timings/, script/ — озвучка, субтитры, тайминги и сценарий.

Пересборка анимации (нужен FFmpeg в PATH): pip install skia-python bpy==4.2.0 numpy;
python3 studio/render.py video ${manifest.id}; python3 studio/blender_export.py ${manifest.id}
`);
  const temp = `${target}.tmp`;
  await writeFile(temp, zipSync(files));
  await rename(temp, target);
  return target;
}
