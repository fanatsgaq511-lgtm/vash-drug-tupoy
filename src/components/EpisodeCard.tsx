"use client";
/* eslint-disable @next/next/no-img-element */
import Link from "next/link";
import { useState } from "react";

type Props = { id: string; number: number; title: string; description: string; duration: string };

export default function EpisodeCard({ id, number, title, description, duration }: Props) {
  const [playing, setPlaying] = useState(false);
  return (
    <article className="flex flex-col overflow-hidden rounded-3xl bg-[#2a2047] ring-1 ring-white/10">
      <div className="relative aspect-[9/16] bg-black">
        {playing ? (
          <video src={`/episodes/${id}/preview.mp4`} controls autoPlay playsInline className="h-full w-full" />
        ) : (
          <button type="button" onClick={() => setPlaying(true)} className="group h-full w-full" aria-label={`Превью серии «${title}»`}>
            <img src={`/episodes/${id}/cover.jpg`} alt={`Обложка серии «${title}»`} className="h-full w-full object-cover" />
            <span className="absolute inset-0 grid place-items-center bg-black/0 transition group-hover:bg-black/25">
              <span className="grid h-16 w-16 place-items-center rounded-full bg-[#ffd23f] pl-1 text-2xl text-[#1d1533] shadow-xl">▶</span>
            </span>
            <span className="absolute right-3 top-3 rounded-lg bg-black/75 px-2 py-1 text-sm font-bold">{duration}</span>
          </button>
        )}
      </div>
      <div className="flex flex-1 flex-col p-5">
        <p className="text-xs font-bold uppercase tracking-widest text-[#ff7a70]">Серия {number}</p>
        <h3 className="mt-1 text-xl font-black leading-tight">{title}</h3>
        <p className="mt-2 flex-1 text-sm text-white/65">{description}</p>
        <Link href={`/episodes/${id}`} className="mt-4 rounded-xl bg-[#ffd23f] py-3 text-center font-black text-[#1d1533] hover:brightness-105">
          Открыть и озвучить
        </Link>
      </div>
    </article>
  );
}
