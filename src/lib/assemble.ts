// Автоматическая сборка серии через FFmpeg. Модуль самодостаточен (без внутренних
// импортов), чтобы его мог запускать и Next.js, и скрипт сборки превью.
import { spawn } from "node:child_process";
import { mkdir, readFile, writeFile, rm } from "node:fs/promises";
import path from "node:path";

export type Word = { text: string; start: number; end: number };
export type SegmentLine = {
  speaker: string;
  text: string;
  emotion: string;
  lead: number;
  speech: number;
  quietStart: number;
};
export type Segment = {
  index: number;
  start: number;
  frames: number;
  action: string;
  face: string;
  line: SegmentLine | null;
  sfx: { name: string; at: number }[];
};
export type Manifest = {
  id: string;
  number: number;
  title: string;
  description: string;
  fps: number;
  width: number;
  height: number;
  duration: number;
  cast: { id: string; name: string; role: string; voice: string; voiceName: string; color: string }[];
  segments: Segment[];
};
/** Озвучка одной реплики. words === null — тайминги распределяются по буквам. */
export type LineAudio = { file: string | null; words: Word[] | null };

export type BuildOptions = {
  ffmpeg: string;
  manifest: Manifest;
  assetsDir: string; // assets/episodes/<id>
  sfxDir: string;
  fontsDir: string;
  outDir: string;
  lines: Record<number, LineAudio>;
  width?: number; // для превью можно уменьшить
  onProgress?: (fraction: number, message: string) => void;
};

const SR = 44100;

export function run(ffmpeg: string, args: string[]): Promise<Buffer> {
  return new Promise((resolve, reject) => {
    const child = spawn(ffmpeg, ["-hide_banner", "-loglevel", "error", "-y", ...args], { stdio: ["ignore", "pipe", "pipe"] });
    const out: Buffer[] = [];
    let err = "";
    child.stdout.on("data", (d: Buffer) => out.push(d));
    child.stderr.on("data", (d: Buffer) => (err = (err + d.toString()).slice(-3000)));
    child.on("error", reject);
    child.on("close", (code) => (code === 0 ? resolve(Buffer.concat(out)) : reject(new Error(`FFmpeg: ${err || code}`))));
  });
}

async function decode(ffmpeg: string, file: string): Promise<Float32Array> {
  const raw = await run(ffmpeg, ["-i", file, "-f", "s16le", "-ac", "1", "-ar", String(SR), "pipe:1"]);
  const out = new Float32Array(Math.floor(raw.length / 2));
  for (let i = 0; i < out.length; i++) out[i] = raw.readInt16LE(i * 2) / 32768;
  return out;
}

function wav(data: Float32Array): Buffer {
  const b = Buffer.alloc(44 + data.length * 2);
  b.write("RIFF", 0);
  b.writeUInt32LE(36 + data.length * 2, 4);
  b.write("WAVEfmt ", 8);
  b.writeUInt32LE(16, 16);
  b.writeUInt16LE(1, 20);
  b.writeUInt16LE(1, 22);
  b.writeUInt32LE(SR, 24);
  b.writeUInt32LE(SR * 2, 28);
  b.writeUInt16LE(2, 32);
  b.writeUInt16LE(16, 34);
  b.write("data", 36);
  b.writeUInt32LE(data.length * 2, 40);
  for (let i = 0; i < data.length; i++) b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, data[i])) * 32767), 44 + i * 2);
  return b;
}

/** Привязывает тайминги к словам исходного текста (с пунктуацией). */
export function alignWords(text: string, timed: Word[] | null, duration: number): Word[] {
  const tokens: string[] = [];
  for (const t of text.split(/\s+/).filter(Boolean)) {
    if (!/[\p{L}\p{N}]/u.test(t) && tokens.length) tokens[tokens.length - 1] += ` ${t}`;
    else tokens.push(t);
  }
  if (timed && timed.length === tokens.length) {
    return tokens.map((t, i) => ({ text: t, start: timed[i].start, end: Math.max(timed[i].end, timed[i].start + 0.05) }));
  }
  const from = timed?.length ? timed[0].start : 0;
  const to = timed?.length ? timed[timed.length - 1].end : duration;
  const weight = (t: string) => t.replace(/[^\p{L}\p{N}]/gu, "").length + 1 + (/[.!?…]$/.test(t) ? 2 : /[,:]$/.test(t) ? 1 : 0);
  const total = tokens.reduce((s, t) => s + weight(t), 0);
  let cursor = from;
  return tokens.map((t) => {
    const len = ((to - from) * weight(t)) / total;
    const w = { text: t, start: cursor, end: cursor + len };
    cursor += len;
    return w;
  });
}

function chunks(words: Word[]): Word[][] {
  const out: Word[][] = [];
  let cur: Word[] = [];
  for (const w of words) {
    if (cur.length && (cur.length >= 3 || cur.map((c) => c.text).join(" ").length + w.text.length > 17)) {
      out.push(cur);
      cur = [];
    }
    cur.push(w);
    if (/[.!?…]$/.test(w.text)) {
      out.push(cur);
      cur = [];
    }
  }
  if (cur.length) out.push(cur);
  return out;
}

type Cue = { start: number; end: number; words: string[]; active: number };

function cues(words: Word[], limit: number): Cue[] {
  const groups = chunks(words);
  const out: Cue[] = [];
  groups.forEach((g, gi) => {
    const groupEnd = Math.min(g[g.length - 1].end + 0.25, groups[gi + 1]?.[0].start ?? limit, limit);
    g.forEach((w, i) => {
      const start = i === 0 ? Math.max(0, w.start - 0.04) : w.start;
      const end = i === g.length - 1 ? groupEnd : g[i + 1].start;
      if (end > start) out.push({ start, end, words: g.map((x) => x.text), active: i });
    });
  });
  return out;
}

function clock(t: number, srt = false): string {
  const unit = srt ? 1000 : 100;
  const total = Math.max(0, Math.round(t * unit));
  const frac = total % unit;
  const s = Math.floor(total / unit);
  const hh = Math.floor(s / 3600);
  const mm = String(Math.floor((s % 3600) / 60)).padStart(2, "0");
  const ss = String(s % 60).padStart(2, "0");
  return srt ? `${String(hh).padStart(2, "0")}:${mm}:${ss},${String(frac).padStart(3, "0")}` : `${hh}:${mm}:${ss}.${String(frac).padStart(2, "0")}`;
}

export function assFile(list: Cue[]): string {
  const head = `[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Tok,Montserrat ExtraBold,100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,9,3,2,90,90,340,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
`;
  return (
    head +
    list
      .map((c) => {
        const text = c.words
          .map((w, i) => {
            const word = w.toUpperCase().replace(/[{}\\]/g, "");
            return i === c.active ? `{\\c&H00E5FF&}${word}{\\c&HFFFFFF&}` : word;
          })
          .join(" ");
        return `Dialogue: 0,${clock(c.start)},${clock(c.end)},Tok,,0,0,0,,${text}`;
      })
      .join("\n") +
    "\n"
  );
}

const srtFile = (list: { start: number; end: number; text: string }[]) =>
  list.map((c, i) => `${i + 1}\n${clock(c.start, true)} --> ${clock(c.end, true)}\n${c.text}\n`).join("\n");

const filterPath = (p: string) => p.replace(/\\/g, "/").replace(/:/g, "\\:").replace(/'/g, "\\'");

export async function buildEpisode(o: BuildOptions) {
  const { manifest: man, ffmpeg } = o;
  const fps = man.fps;
  const progress = o.onProgress ?? (() => {});
  const work = path.join(o.outDir, "parts");
  await mkdir(work, { recursive: true });

  progress(0.02, "Разбираю аудиодорожки реплик");
  const plan = [];
  let cursor = 0; // в кадрах
  for (const seg of man.segments) {
    const planned = seg.frames / fps;
    let audio: Float32Array | null = null;
    let ratio = 1;
    let words: Word[] = [];
    let audioAt = 0;
    if (seg.line) {
      const la = o.lines[seg.index];
      let length = seg.line.speech;
      if (la?.file) {
        audio = await decode(ffmpeg, la.file);
        length = audio.length / SR;
      }
      // Растягиваем сцену под реальную длину реплики; не ускоряем действия сильнее чем в 1.4 раза.
      ratio = Math.max(0.72, length / seg.line.speech);
      audioAt = Math.min(seg.line.lead * ratio, 0.35);
      const frames = Math.max(Math.round(planned * ratio * fps), Math.ceil((audioAt + length + 0.15) * fps));
      ratio = frames / seg.frames;
      words = alignWords(seg.line.text, la?.words ?? null, length);
    }
    const frames = Math.max(1, Math.round(seg.frames * ratio));
    plan.push({ seg, ratio, frames, startFrame: cursor, audio, audioAt, words });
    cursor += frames;
  }
  const duration = cursor / fps;

  // ---- звук: отдельно голоса и эффекты, одна общая шкала времени ----
  const size = Math.round(duration * SR);
  const voice = new Float32Array(size);
  const effects = new Float32Array(size);
  const cache: Record<string, Float32Array> = {};
  const put = (dst: Float32Array, src: Float32Array, at: number, gain = 1) => {
    const off = Math.round(at * SR);
    for (let i = 0; i < src.length && off + i < dst.length; i++) dst[off + i] += src[i] * gain;
  };
  for (const p of plan) {
    const t0 = p.startFrame / fps;
    if (p.audio) put(voice, p.audio, t0 + p.audioAt);
    for (const s of p.seg.sfx) {
      cache[s.name] ??= await decode(ffmpeg, path.join(o.sfxDir, `${s.name}.wav`));
      put(effects, cache[s.name], t0 + s.at * p.ratio, p.seg.line ? 0.45 : 0.8);
    }
  }
  const mixed = voice.map((v, i) => v + effects[i]);
  await writeFile(path.join(work, "voice.wav"), wav(voice));
  await writeFile(path.join(work, "mix.wav"), wav(mixed));
  await writeFile(path.join(work, "sfx.wav"), wav(effects));

  // ---- субтитры ----
  const all: Cue[] = [];
  const srt: { start: number; end: number; text: string }[] = [];
  const timings: unknown[] = [];
  // ---- видео по сценам ----
  const width = o.width ?? man.width;
  const height = Math.round((width * man.height) / man.width);
  const list: string[] = [];
  let done = 0;
  for (const p of plan) {
    const { seg } = p;
    const len = p.frames / fps;
    const t0 = p.startFrame / fps;
    const words = p.words.map((w) => ({ text: w.text, start: w.start + p.audioAt, end: w.end + p.audioAt }));
    const local = cues(words, len);
    all.push(...local.map((c) => ({ ...c, start: c.start + t0, end: c.end + t0 })));
    for (const g of chunks(words)) srt.push({ start: t0 + g[0].start, end: t0 + g[g.length - 1].end, text: g.map((w) => w.text).join(" ") });
    timings.push({ scene: seg.index + 1, start: t0, duration: len, speaker: seg.line?.speaker ?? null, text: seg.line?.text ?? null, words: words.map((w) => ({ ...w, start: w.start + t0, end: w.end + t0 })) });

    const speaking: [number, number][] = [];
    for (const w of words) {
      const a = w.start - 0.03;
      const b = w.end + 0.03;
      const last = speaking[speaking.length - 1];
      if (last && a - last[1] < 0.14) last[1] = b;
      else speaking.push([a, b]);
    }
    const stretch = `setpts=(PTS-STARTPTS)*${p.ratio.toFixed(6)},fps=${fps},tpad=stop_mode=clone:stop_duration=1`;
    const src = (file: string, from: number) => ["-ss", Math.max(0, from / fps - 0.001).toFixed(4), "-t", (seg.frames / fps).toFixed(4), "-i", path.join(o.assetsDir, file)];
    const inputs = src("talk.mp4", seg.start);
    let graph = `[0:v]${stretch}[v]`;
    if (seg.line) {
      inputs.push(...src("quiet.mp4", seg.line.quietStart));
      const open = speaking.map(([a, b]) => `between(t,${a.toFixed(3)},${b.toFixed(3)})`).join("+") || "0";
      graph = `[0:v]${stretch}[talk];[1:v]${stretch}[quiet];[talk][quiet]overlay=enable='not(${open})'[v]`;
    }
    let tail = `[v]scale=${width}:${height}`;
    if (local.length) {
      const ass = path.join(work, `s${seg.index}.ass`);
      await writeFile(ass, assFile(local));
      tail += `,ass='${filterPath(ass)}':fontsdir='${filterPath(o.fontsDir)}'`;
    }
    const part = path.join(work, `s${String(seg.index).padStart(3, "0")}.mp4`);
    await run(ffmpeg, [
      ...inputs,
      "-filter_complex", `${graph};${tail},format=yuv420p[out]`,
      "-map", "[out]", "-an", "-frames:v", String(p.frames), "-r", String(fps),
      "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-video_track_timescale", "12288",
      part,
    ]);
    list.push(`file '${path.basename(part)}'`);
    done++;
    progress(0.08 + (0.82 * done) / plan.length, `Монтирую сцену ${done} из ${plan.length}`);
  }

  progress(0.92, "Склеиваю ролик и свожу звук");
  const concat = path.join(work, "list.txt");
  await writeFile(concat, list.join("\n"));
  const video = path.join(work, "video.mp4");
  await run(ffmpeg, ["-f", "concat", "-safe", "0", "-i", concat, "-c", "copy", video]);
  const mux = (audio: string, target: string) =>
    run(ffmpeg, ["-i", video, "-i", path.join(work, audio), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", path.join(o.outDir, target)]);
  await mux("mix.wav", "final.mp4");
  await mux("sfx.wav", "silent.mp4");
  await run(ffmpeg, ["-i", path.join(work, "voice.wav"), "-c:a", "libmp3lame", "-b:a", "192k", path.join(o.outDir, "voice.mp3")]);
  await writeFile(path.join(o.outDir, "subtitles.ass"), assFile(all));
  await writeFile(path.join(o.outDir, "subtitles.srt"), srtFile(srt));
  await writeFile(path.join(o.outDir, "timings.json"), JSON.stringify({ fps, duration, scenes: timings }, null, 2));
  await rm(work, { recursive: true, force: true });
  progress(1, "Готово");
  return { duration };
}

export async function loadManifest(assetsDir: string): Promise<Manifest> {
  return JSON.parse(await readFile(path.join(assetsDir, "manifest.json"), "utf8")) as Manifest;
}
