import { integer, pgTable, real, text, timestamp } from "drizzle-orm/pg-core";

/** История задач генерации. API-ключ здесь намеренно не хранится. */
export const generationJobs = pgTable("generation_jobs", {
  id: text("id").primaryKey(),
  episodeId: text("episode_id").notNull(),
  status: text("status").notNull(),
  progress: integer("progress").notNull().default(0),
  message: text("message").notNull().default(""),
  duration: real("duration"),
  createdAt: timestamp("created_at", { withTimezone: true }).notNull().defaultNow(),
});
