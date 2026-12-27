import { existsSync } from "node:fs";
import path from "node:path";
import { loadManifest, type Manifest } from "./assemble";

export const EPISODE_IDS = ["egg", "pc", "shelf", "math", "date"] as const;

export const ROOT = /* turbopackIgnore: true */ process.cwd();
export const episodeDir = (id: string) => path.join(ROOT, "assets", "episodes", id);
export const jobDir = (id: string) => path.join(ROOT, "storage", "jobs", id);

export const isEpisode = (id: string): boolean => (EPISODE_IDS as readonly string[]).includes(id);

export async function getEpisode(id: string): Promise<Manifest | null> {
  if (!isEpisode(id) || !existsSync(path.join(episodeDir(id), "manifest.json"))) return null;
  return loadManifest(episodeDir(id));
}

export async function getEpisodes(): Promise<Manifest[]> {
  const all = await Promise.all(EPISODE_IDS.map(getEpisode));
  return all.filter((e): e is Manifest => e !== null);
}

export const formatDuration = (s: number) => `${Math.floor(s / 60)}:${String(Math.round(s) % 60).padStart(2, "0")}`;
