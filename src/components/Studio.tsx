"use client";

import { useEffect, useRef, useState } from "react";

type Job = { id: string; status: "queued" | "voice" | "render" | "done" | "error"; progress: number; message: string; duration: number | null };

// Ключ живёт только в памяти вкладки: не пишется в localStorage, cookies или URL.
let rememberedKey = "";

const DOWNLOADS = [
  { kind: "audio", label: "Скачать озвучку", hint: "MP3 · все голоса" },
  { kind: "video", label: "Скачать видео", hint: "MP4 без озвучки" },
  { kind: "final", label: "Скачать видео с озвучкой", hint: "MP4 · 1080×1920" },
  { kind: "zip", label: "Скачать весь проект", hint: "ZIP с исходниками" },
] as const;

export default function Studio({ episodeId }: { episodeId: string }) {
  const [apiKey, setApiKey] = useState("");
  const [job, setJob] = useState<Job | null>(null);
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);
  const restored = useRef(false);
  const storageKey = `tok-job-${episodeId}`;
  const busy = sending || (!!job && job.status !== "done" && job.status !== "error");
  const done = job?.status === "done";

  useEffect(() => {
    if (restored.current) return;
    restored.current = true;
    const id = sessionStorage.getItem(storageKey);
    const saved = rememberedKey;
    void (async () => {
      if (saved) setApiKey(saved);
      if (!id) return;
      const res = await fetch(`/api/jobs/${id}`).catch(() => null);
      if (res?.ok) setJob((await res.json()) as Job);
    })();
  }, [storageKey]);

  useEffect(() => {
    if (!job || job.status === "done" || job.status === "error") return;
    const timer = setTimeout(async () => {
      const res = await fetch(`/api/jobs/${job.id}`, { cache: "no-store" }).catch(() => null);
      if (res?.ok) setJob((await res.json()) as Job);
      else if (res?.status === 404) setJob({ ...job, status: "error", message: "Задача потерялась после перезапуска сервера. Запустите заново." });
      else setJob({ ...job });
    }, 1200);
    return () => clearTimeout(timer);
  }, [job]);

  async function generate(event: React.FormEvent) {
    event.preventDefault();
    setError("");
    if (!apiKey.trim()) return setError("Сначала вставьте Fish Audio API Key.");
    setSending(true);
    try {
      const res = await fetch(`/api/episodes/${episodeId}/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ apiKey: apiKey.trim() }),
      });
      const data = (await res.json()) as Job & { error?: string };
      if (!res.ok) throw new Error(data.error ?? "Не удалось запустить генерацию");
      sessionStorage.setItem(storageKey, data.id);
      setJob(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Не удалось запустить генерацию");
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="mt-8 grid grid-cols-1 gap-8 md:grid-cols-[minmax(0,380px)_minmax(0,1fr)]">
      <div className="mx-auto w-full max-w-[380px]">
        <p className="mb-2 text-sm font-bold text-white/70">{done ? "Готовый мультфильм с озвучкой" : "Предпросмотр (субтитры и эффекты, без голосов)"}</p>
        <div className="overflow-hidden rounded-3xl border-[5px] border-black bg-black">
          <video
            key={done ? job.id : "preview"}
            src={done ? `/api/jobs/${job.id}/final` : `/episodes/${episodeId}/preview.mp4`}
            poster={`/episodes/${episodeId}/cover.jpg`}
            controls
            playsInline
            preload="metadata"
            className="aspect-[9/16] w-full"
          />
        </div>
      </div>

      <div className="min-w-0 space-y-6">
        <form onSubmit={generate} className="rounded-3xl bg-[#2a2047] p-6 ring-1 ring-white/10">
          <label htmlFor="key" className="text-lg font-black">Fish Audio API Key</label>
          <p className="mt-1 text-sm text-white/60">
            Единственный ключ, который нужен. Хранится только в памяти на время генерации и не попадает в файлы и архив.
          </p>
          <div className="mt-3 flex gap-2">
            <input
              id="key"
              type="password"
              autoComplete="off"
              spellCheck={false}
              value={apiKey}
              onChange={(e) => {
                setApiKey(e.target.value);
                rememberedKey = e.target.value;
              }}
              placeholder="Вставьте ключ сюда"
              className="min-w-0 flex-1 rounded-xl border-2 border-white/15 bg-[#1d1533] px-4 py-3 outline-none focus:border-[#ffd23f]"
            />
            <button
              type="button"
              onClick={() => {
                setApiKey("");
                rememberedKey = "";
              }}
              className="rounded-xl border-2 border-white/15 px-4 text-sm font-bold hover:border-[#ff7a70]"
            >
              Очистить
            </button>
          </div>
          <button type="submit" disabled={busy} className="mt-4 w-full rounded-2xl bg-[#ffd23f] py-4 text-lg font-black text-[#1d1533] disabled:cursor-wait disabled:opacity-60">
            {busy ? "Генерация идёт…" : done ? "Сгенерировать озвучку заново" : "Сгенерировать озвучку"}
          </button>
          {error && <p role="alert" className="mt-3 rounded-xl bg-red-500/20 p-3 text-sm">{error}</p>}
          {job && (
            <div className="mt-4" aria-live="polite">
              {job.status === "error" ? (
                <p role="alert" className="rounded-xl bg-red-500/20 p-3 text-sm">⚠️ {job.message}</p>
              ) : (
                <>
                  <div className="flex justify-between text-sm font-semibold">
                    <span>{job.message}</span>
                    <span>{job.progress}%</span>
                  </div>
                  <div className="mt-2 h-3 overflow-hidden rounded-full bg-black/40">
                    <div className="h-full rounded-full bg-[#57c46b] transition-all duration-700" style={{ width: `${job.progress}%` }} />
                  </div>
                </>
              )}
            </div>
          )}
        </form>

        <section>
          <h2 className="text-lg font-black">Скачать</h2>
          {!done && <p className="text-sm text-white/50">Кнопки станут активны после генерации озвучки.</p>}
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            {DOWNLOADS.map((d) => {
              const body = (
                <>
                  <span className="block font-black">{d.label}</span>
                  <span className="block text-xs opacity-60">{d.hint}</span>
                </>
              );
              return done ? (
                <a key={d.kind} href={`/api/jobs/${job.id}/${d.kind}?download=1`} download className={`rounded-2xl p-4 text-left hover:brightness-110 ${d.kind === "final" ? "bg-[#57c46b] text-[#10240f]" : "bg-white text-[#1d1533]"}`}>
                  {body}
                </a>
              ) : (
                <button key={d.kind} type="button" disabled className="cursor-not-allowed rounded-2xl bg-white/10 p-4 text-left text-white/50">
                  {body}
                </button>
              );
            })}
          </div>
        </section>
      </div>
    </div>
  );
}
