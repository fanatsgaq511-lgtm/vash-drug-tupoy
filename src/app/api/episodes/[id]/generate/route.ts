import { startJob } from "@/lib/jobs";
import { getEpisode } from "@/lib/series";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export async function POST(request: Request, { params }: { params: Promise<{ id: string }> }) {
  const manifest = await getEpisode((await params).id);
  if (!manifest) return Response.json({ error: "Серия не найдена" }, { status: 404 });
  const body = (await request.json().catch(() => null)) as { apiKey?: unknown } | null;
  const apiKey = typeof body?.apiKey === "string" ? body.apiKey.trim() : "";
  if (!/^[\x21-\x7e]{8,300}$/.test(apiKey)) {
    return Response.json({ error: "Вставьте корректный Fish Audio API Key" }, { status: 400 });
  }
  const job = await startJob(manifest, apiKey);
  return Response.json(job, { status: 202 });
}
