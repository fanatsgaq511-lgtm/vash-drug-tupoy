// Единственный внешний API проекта — Fish Audio (только озвучка). Ключ не логируется и не сохраняется.
import type { Word } from "./assemble";

const BASE = () => process.env.FISH_API_BASE || "https://api.fish.audio";

/** Запасной голос на случай, если основной удалён из библиотеки Fish Audio. */
export const FALLBACK_VOICES: Record<string, string> = {
  vitya: "e43aaac9114549edbfbfa1e4b861ed49",
  lyoha: "868377a7b08f4c0d9acf8c9f059571aa",
  masha: "b8eb94494a8f4f698201f5d14f70f535",
  zina: "f14e1f9fb32d4dbd8cd5b40a0fef86a5",
  gena: "4177b0a68e4e46879c8e228ae388934f",
};

// Эмоциональные подсказки s3-pro в квадратных скобках (не произносятся).
const CUES: Record<string, string> = {
  proud: "[confident]", smug: "[smug]", excited: "[excited]", sarcastic: "[sarcastic]", scared: "[scared]",
  surprised: "[surprised]", angry: "[angry]", sad: "[sad]", confused: "[confused]", embarrassed: "[embarrassed]",
  happy: "[happy]", flat: "[calm]", think: "[thoughtful]", neutral: "",
};

export class FishError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
  }
}

async function request(apiKey: string, endpoint: string, model: string, body: unknown): Promise<Response> {
  for (let attempt = 0; ; attempt++) {
    let res: Response;
    try {
      res = await fetch(`${BASE()}${endpoint}`, {
        method: "POST",
        headers: { Authorization: `Bearer ${apiKey}`, "Content-Type": "application/json", model },
        body: JSON.stringify(body),
        signal: AbortSignal.timeout(90_000),
      });
    } catch {
      if (attempt < 2) continue;
      throw new FishError("Нет связи с Fish Audio. Проверьте интернет и повторите.", 0);
    }
    if ((res.status === 429 || res.status >= 500) && attempt < 4) {
      await new Promise((r) => setTimeout(r, 1500 * (attempt + 1)));
      continue;
    }
    return res;
  }
}

async function failure(res: Response): Promise<FishError> {
  const detail = await res.text().then((t) => t.slice(0, 200), () => "");
  const text: Record<number, string> = {
    401: "Fish Audio не принял API-ключ. Проверьте, что ключ скопирован полностью.",
    402: "На балансе Fish Audio недостаточно средств (и бесплатная модель недоступна).",
    403: "Для этого ключа доступ к озвучке запрещён.",
    429: "Fish Audio: слишком много запросов. Подождите минуту и повторите.",
  };
  return new FishError(text[res.status] ?? `Fish Audio вернул ошибку ${res.status}. ${detail}`, res.status);
}

async function parseStream(res: Response): Promise<{ audio: Buffer; words: Word[] | null }> {
  const raw = await res.text();
  const audio: Buffer[] = [];
  const snapshots = new Map<number, Word[]>();
  for (const row of raw.split(/\r?\n/)) {
    if (!row.startsWith("data:")) continue;
    let event: { audio_base64?: string; alignment?: { segments?: Word[] } | null; chunk_seq?: number; chunk_audio_offset_sec?: number };
    try {
      event = JSON.parse(row.slice(5).trim());
    } catch {
      continue;
    }
    if (event.audio_base64) audio.push(Buffer.from(event.audio_base64, "base64"));
    if (event.alignment?.segments) {
      const off = event.chunk_audio_offset_sec ?? 0;
      snapshots.set(event.chunk_seq ?? 0, event.alignment.segments.map((s) => ({ text: s.text, start: s.start + off, end: s.end + off })));
    }
  }
  const words = [...snapshots.entries()]
    .sort((a, b) => a[0] - b[0])
    .flatMap((e) => e[1])
    .filter((w) => !/[\[\]]/.test(w.text) && /[\p{L}\p{N}]/u.test(w.text));
  return { audio: Buffer.concat(audio), words: words.length ? words : null };
}

export type Synth = { audio: Buffer; words: Word[] | null; model: string };

export async function synthesize(apiKey: string, text: string, emotion: string, voiceId: string, preferred = "s3-pro"): Promise<Synth> {
  const body = {
    text: [CUES[emotion] ?? "", text].filter(Boolean).join(" "),
    reference_id: voiceId,
    format: "mp3",
    mp3_bitrate: 192,
    language: "ru",
    latency: "normal",
    normalize: true,
  };
  let model = preferred;
  let res = await request(apiKey, "/v1/tts/stream/with-timestamp", model, body);
  if (res.status === 402 && model !== "s3-pro-free") {
    model = "s3-pro-free";
    res = await request(apiKey, "/v1/tts/stream/with-timestamp", model, body);
  }
  if (res.ok) {
    const parsed = await parseStream(res);
    if (parsed.audio.length > 500) return { ...parsed, model };
  } else if (res.status !== 404) {
    throw await failure(res);
  }
  // Запасной путь без таймкодов: обычный TTS.
  res = await request(apiKey, "/v1/tts", model, body);
  if (!res.ok) throw await failure(res);
  const audio = Buffer.from(await res.arrayBuffer());
  if (audio.length < 500) throw new FishError("Fish Audio вернул пустой аудиофайл.", 502);
  return { audio, words: null, model };
}
