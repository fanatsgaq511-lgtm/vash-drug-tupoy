/* eslint-disable @next/next/no-img-element */
import Link from "next/link";
import EpisodeCard from "@/components/EpisodeCard";
import { formatDuration, getEpisodes } from "@/lib/series";

export default async function HomePage() {
  const episodes = await getEpisodes();
  const heroes = [...new Map(episodes.flatMap((e) => e.cast).map((c) => [c.id, c])).values()];
  const first = episodes[0];

  return (
    <main className="mx-auto max-w-6xl px-5 pb-20">
      <section className="grid items-center gap-10 py-12 md:grid-cols-[1.4fr_1fr]">
        <div>
          <p className="text-sm font-bold uppercase tracking-[0.2em] text-[#ff7a70]">Мультсериал · {episodes.length} серий · 9:16</p>
          <h1 className="mt-4 text-5xl font-black uppercase leading-[0.95] sm:text-7xl">
            Ваш друг <span className="text-[#ffd23f]">тупой</span>
          </h1>
          <p className="mt-6 max-w-xl text-lg text-white/75">
            Витя уверен, что он гений. Яйцо о лоб, молоток против вируса, два плюс два равно пять и кактус на свидании.
            Выберите серию, вставьте ключ Fish Audio — и герои заговорят.
          </p>
          {first && (
            <Link href={`/episodes/${first.id}`} className="mt-8 inline-block rounded-2xl bg-[#ffd23f] px-7 py-4 text-lg font-black text-[#1d1533] shadow-[0_6px_0_#b98e10] transition hover:translate-y-0.5 hover:shadow-[0_4px_0_#b98e10]">
              ▶ Смотреть первую серию
            </Link>
          )}
        </div>
        {first && (
          <div className="mx-auto w-full max-w-[280px] rotate-2 overflow-hidden rounded-[2rem] border-[6px] border-black bg-black shadow-2xl">
            <video src={`/episodes/${first.id}/preview.mp4`} poster={`/episodes/${first.id}/cover.jpg`} autoPlay muted loop playsInline className="aspect-[9/16] w-full" />
          </div>
        )}
      </section>

      <section id="episodes" className="scroll-mt-6">
        <h2 className="text-3xl font-black">Серии</h2>
        <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {episodes.map((e) => (
            <EpisodeCard key={e.id} id={e.id} number={e.number} title={e.title} description={e.description} duration={formatDuration(e.duration)} />
          ))}
        </div>
      </section>

      <section id="heroes" className="mt-16 scroll-mt-6">
        <h2 className="text-3xl font-black">Герои</h2>
        <ul className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {heroes.map((h) => (
            <li key={h.id} className="rounded-2xl border-l-8 bg-white/5 p-4" style={{ borderColor: h.color }}>
              <p className="text-lg font-black">{h.name}</p>
              <p className="text-sm text-white/70">{h.role}</p>
              <p className="mt-1 text-xs text-white/45">Голос Fish Audio: {h.voiceName}</p>
            </li>
          ))}
        </ul>
        <details className="mt-6 rounded-2xl bg-white/5 p-4">
          <summary className="cursor-pointer font-bold">Листы моделей: спереди, 3/4, сбоку и сзади</summary>
          <img src="/series/models.jpg" alt="Модели персонажей с четырёх ракурсов" className="mx-auto mt-4 w-full max-w-3xl rounded-xl" loading="lazy" />
        </details>
      </section>
    </main>
  );
}
