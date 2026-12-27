import { getJob } from "@/lib/jobs";

export const dynamic = "force-dynamic";

export async function GET(_: Request, { params }: { params: Promise<{ jobId: string }> }) {
  const job = await getJob((await params).jobId);
  if (!job) return Response.json({ error: "Задача не найдена" }, { status: 404 });
  return Response.json(job, { headers: { "Cache-Control": "no-store" } });
}
