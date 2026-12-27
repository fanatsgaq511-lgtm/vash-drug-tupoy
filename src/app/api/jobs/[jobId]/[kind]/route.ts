import { createReadStream } from "node:fs";
import { stat } from "node:fs/promises";
import path from "node:path";
import { Readable } from "node:stream";
import { buildArchive } from "@/lib/archive";
import { getJob } from "@/lib/jobs";
import { getEpisode, jobDir } from "@/lib/series";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

const FILES = {
  audio: { file: "voice.mp3", type: "audio/mpeg", suffix: "ozvuchka.mp3" },
  video: { file: "silent.mp4", type: "video/mp4", suffix: "video-bez-ozvuchki.mp4" },
  final: { file: "final.mp4", type: "video/mp4", suffix: "video-s-ozvuchkoy.mp4" },
  zip: { file: "project.zip", type: "application/zip", suffix: "project.zip" },
} as const;

export async function GET(request: Request, { params }: { params: Promise<{ jobId: string; kind: string }> }) {
  const { jobId, kind } = await params;
  const spec = Object.hasOwn(FILES, kind) ? FILES[kind as keyof typeof FILES] : null;
  const job = await getJob(jobId);
  if (!spec || !job || job.status !== "done") return Response.json({ error: "Файл ещё не готов" }, { status: 404 });

  const dir = jobDir(job.id);
  let file = path.join(dir, spec.file);
  if (kind === "zip") {
    const manifest = await getEpisode(job.episodeId);
    if (manifest) file = await buildArchive(manifest, dir).catch(() => "");
  }
  const info = file ? await stat(file).catch(() => null) : null;
  if (!info) return Response.json({ error: "Файл удалён. Сгенерируйте серию заново." }, { status: 410 });

  const headers: Record<string, string> = { "Content-Type": spec.type, "Accept-Ranges": "bytes", "Cache-Control": "no-store" };
  if (new URL(request.url).searchParams.has("download")) {
    headers["Content-Disposition"] = `attachment; filename="vash-drug-tupoy_${job.episodeId}_${spec.suffix}"`;
  }
  const range = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get("range") ?? "");
  let start = 0;
  let end = info.size - 1;
  let status = 200;
  if (range && (range[1] || range[2])) {
    if (range[1]) {
      start = Number(range[1]);
      if (range[2]) end = Math.min(end, Number(range[2]));
    } else {
      start = Math.max(0, info.size - Number(range[2]));
    }
    if (start > end) return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${info.size}` } });
    status = 206;
    headers["Content-Range"] = `bytes ${start}-${end}/${info.size}`;
  }
  headers["Content-Length"] = String(end - start + 1);
  return new Response(Readable.toWeb(createReadStream(file, { start, end })) as ReadableStream, { status, headers });
}
