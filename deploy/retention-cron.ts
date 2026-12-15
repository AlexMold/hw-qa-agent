// Nightly 30-day retention cron (task 11, R7.S3, D013).
// Deletes rows older than 30 days by created_at from all six tables. The SQL
// mirrors backend/src/taxdome_qa/store/retention.py (same statements, same
// FK-safe order: children before parents). Wired into deploy/wrangler.jsonc
// triggers by the deploy task (13); the locked evidence for the DELETE logic
// is docs/evidence/retention.json (local run of these same statements).

interface D1Result {
  success: boolean;
  meta: { changes: number };
}
interface D1PreparedStatement {
  run(): Promise<D1Result>;
}
interface D1Database {
  prepare(sql: string): D1PreparedStatement;
}
interface Env {
  DB: D1Database;
}
interface ScheduledEvent {
  cron: string;
  scheduledTime: number;
}

const RETENTION_DAYS = 30;
const TABLES = ["spans", "feedback", "turns", "traces", "query_events", "sessions"];

export default {
  async scheduled(_event: ScheduledEvent, env: Env, _ctx: unknown): Promise<void> {
    for (const table of TABLES) {
      const result = await env.DB.prepare(
        `DELETE FROM ${table} WHERE julianday(created_at) < julianday('now', '-${RETENTION_DAYS} days')`
      ).run();
      console.log(
        JSON.stringify({ event: "retention", table, deleted: result.meta.changes })
      );
    }
  },
};