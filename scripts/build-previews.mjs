// Превью серий (с субтитрами и эффектами, без озвучки): node --experimental-strip-types scripts/build-previews.mjs
import { copyFile, mkdir, mkdtemp, rm } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import ffmpeg from "ffmpeg-static";
import { buildEpisode, loadManifest } from "../src/lib/assemble.ts";

const root = process.cwd();
for (const id of ["egg", "pc", "shelf", "math", "date"]) {
  const assetsDir = path.join(root, "assets", "episodes", id);
  const outDir = await mkdtemp(path.join(os.tmpdir(), `preview-${id}-`));
  const manifest = await loadManifest(assetsDir);
  await buildEpisode({
    ffmpeg,
    manifest,
    assetsDir,
    outDir,
    sfxDir: path.join(root, "assets", "sfx"),
    fontsDir: path.join(root, "assets", "fonts"),
    lines: {},
    width: 540,
  });
  await mkdir(path.join(root, "public", "episodes", id), { recursive: true });
  await copyFile(path.join(outDir, "silent.mp4"), path.join(root, "public", "episodes", id, "preview.mp4"));
  await rm(outDir, { recursive: true, force: true });
  console.log(id, "preview ok");
}
