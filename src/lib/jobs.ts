import { randomUUID } from "node:crypto";
import { mkdir, readdir, rm, stat, writeFile } from "node:fs/promises";
import path from "node:path";
import ffmpegPath from "ffmpeg-static";
import { eq } from "drizzle-orm";
import { buildEpisode, type LineAudio, type Manifest } from "./assemble";
import { FALLBACK_VOICES, FishError, synthesize } from "./fish";
import { episodeDir, jobDir, ROOT } from "./series";

export type Job = {
  id: string;
  episodeId: string;
  status: "queued" | "voice" | "render" | "done" | "error";
  progress: number;
  message: string;
  duration: number | null;
};

const store = globalThis as typeof globalThis & { __tokJobs?: Map<string, Job>; __tokQueue?: Promise<void> };
const jobs = (store.__tokJobs ??= new Map<string, Job>());

/** База необязательна: при локальном запуске без PostgreSQL статусы живут в памяти. */
async function database() {
  const url = process.env.DATABASE_URL;
  if (!url || url.includes("no-database")) return null;
  try {
    const [{ db }, { generationJobs }] = await Promise.all([import("@/db"), import("@/db/schema")]);
    return { db, generationJobs };
  } catch {
    return null;
  }
}

async function persist(job: Job) {
  const d = await database();
  if (!d) return;
  const row = { status: job.status, progress: job.progress, message: job.message, duration: job.duration };
  try {
    await d.db
      .insert(d.generationJobs)
      .values({ id: job.id, episodeId: job.episodeId, ...row })
      .onConflictDoUpdate({ target: d.generationJobs.id, set: row });
  } catch {
    // База недоступна — генерация всё равно продолжается.
  }
}

export async function getJob(id: string): Promise<Job | null> {
  const live = jobs.get(id);
  if (live) return live;
  const d = await database();
  if (!d) return null;
  try {
    const [row] = await d.db.select().from(d.generationJobs).where(eq(d.generationJobs.id, id)).limit(1);
    if (!row) return null;
    const job: Job = { id, episodeId: row.episodeId, status: row.status as Job["status"], progress: row.progress, message: row.message, duration: row.duration };
    if (job.status !== "done" && job.status !== "error") {
      return { ...job, status: "error", message: "Сервер перезапускался. Запустите генерацию заново." };
    }
    return job;
  } catch {
    return null;
  }
}

async function cleanup() {
  const base = path.dirname(jobDir("x"));
  const names = await readdir(base).catch(() => [] as string[]);
  for (const name of names) {
    const info = await stat(path.join(base, name)).catch(() => null);
    if (info && Date.now() - info.mtimeMs > 12 * 3600_000) await rm(path.join(base, name), { recursive: true, force: true });
  }
}

async function work(job: Job, manifest: Manifest, apiKey: string) {
  const update = (patch: Partial<Job>) => {
    Object.assign(job, patch);
    void persist(job);
  };
  try {
    const dir = jobDir(job.id);
    const audioDir = path.join(dir, "audio");
    await mkdir(audioDir, { recursive: true });
    const lines: Record<number, LineAudio> = {};
    const spoken = manifest.segments.filter((s) => s.line);
    const voices: Record<string, string> = {};
    for (const c of manifest.cast) voices[c.id] = c.voice;
    let model = "s3-pro";

    for (const [n, seg] of spoken.entries()) {
      const line = seg.line!;
      const who = manifest.cast.find((c) => c.id === line.speaker)!;
      update({ status: "voice", progress: Math.round((n / spoken.length) * 45), message: `Озвучиваю реплику ${n + 1} из ${spoken.length}: ${who.name}` });
      let result;
      try {
        result = await synthesize(apiKey, line.text, line.emotion, voices[line.speaker], model);
      } catch (e) {
        const fallback = FALLBACK_VOICES[line.speaker];
        const missingVoice = e instanceof FishError && (e.status === 400 || e.status === 404);
        if (!missingVoice || voices[line.speaker] === fallback) throw e;
        voices[line.speaker] = fallback;
        result = await synthesize(apiKey, line.text, line.emotion, fallback, model);
      }
      model = result.model;
      const file = path.join(audioDir, `line_${String(n + 1).padStart(2, "0")}_${line.speaker}.mp3`);
      await writeFile(file, result.audio);
      lines[seg.index] = { file, words: result.words };
    }
    apiKey = ""; // ключ больше не нужен

    update({ status: "render", progress: 45, message: "Монтирую ролик" });
    const built = await buildEpisode({
      ffmpeg: ffmpegPath as unknown as string,
      manifest,
      assetsDir: episodeDir(job.episodeId),
      sfxDir: path.join(ROOT, "assets", "sfx"),
      fontsDir: path.join(ROOT, "assets", "fonts"),
      outDir: dir,
      lines,
      onProgress: (f, message) => update({ progress: 45 + Math.round(f * 54), message }),
    });
    update({ status: "done", progress: 100, message: "Готово!", duration: built.duration });
  } catch (e) {
    const raw = e instanceof Error ? e.message : String(e);
    const safe = apiKey ? raw.split(apiKey).join("***") : raw;
    update({ status: "error", message: safe.slice(0, 400) });
  }
}

export async function startJob(manifest: Manifest, apiKey: string): Promise<Job> {
  await cleanup();
  const job: Job = { id: randomUUID(), episodeId: manifest.id, status: "queued", progress: 0, message: "В очереди…", duration: null };
  jobs.set(job.id, job);
  await persist(job);
  // По одной сборке за раз, чтобы не перегружать компьютер.
  store.__tokQueue = (store.__tokQueue ?? Promise.resolve()).then(() => work(job, manifest, apiKey));
  return job;
}
