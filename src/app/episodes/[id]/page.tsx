/* eslint-disable @next/next/no-img-element */
import Link from "next/link";
import { notFound } from "next/navigation";
import Studio from "@/components/Studio";
import { EPISODE_IDS, formatDuration, getEpisode } from "@/lib/series";

export function generateStaticParams() {
  return EPISODE_IDS.map((id) => ({ id }));
}

export default async function EpisodePage({ params }: { params: Promise<{ id: string }> }) {
  const episode = await getEpisode((await params).id);
  if (!episode) notFound();

  return (
    <main className="mx-auto max-w-5xl px-5 pb-20 pt-8">
      <Link href="/#episodes" className="text-sm font-semibold text-white/60 hover:text-[#ffd23f]">← Все серии</Link>
      <div className="mt-4 flex items-start gap-5">
        <img src={`/episodes/${episode.id}/cover.jpg`} alt="Обложка серии" className="w-24 shrink-0 rounded-2xl ring-2 ring-white/15 sm:w-32" />
        <div>
          <p className="text-xs font-bold uppercase tracking-widest text-[#ff7a70]">Серия {episode.number} · {formatDuration(episode.duration)}</p>
          <h1 className="mt-1 text-3xl font-black leading-tight sm:text-4xl">{episode.title}</h1>
          <p className="mt-2 text-white/70">{episode.description}</p>
          <ul className="mt-3 flex flex-wrap gap-2">
            {episode.cast.map((c) => (
              <li key={c.id} className="rounded-full px-3 py-1 text-sm font-bold text-[#1d1533]" style={{ background: c.color }} title={c.role}>
                {c.name}
              </li>
            ))}
          </ul>
        </div>
      </div>
      <Studio episodeId={episode.id} />
    </main>
  );
}
