// Worker entry (task 13, D013): routes /api/* + /health to the FastAPI container,
// everything else to Workers Static Assets (the built web UI). The scheduled
// handler keeps the container warm during business hours (R6.S2) and runs the
// nightly 30-day retention DELETE (R7.S3, deploy/retention-cron.ts).
//
// Container lifecycle uses the Durable Object Container API (the `default`
// scheduling policy is deprecated): one named DO ("singleton") owns one
// container instance, so the in-process rate limits (2 rps / 20 in-flight)
// stay global. Secrets reach the container as env at start(); they are fixed
// for the instance lifetime, so a secret change takes effect on next start.

import { DurableObject } from "cloudflare:workers";
import retention from "./retention-cron";

interface Env {
  QA_CONTAINER: DurableObjectNamespace<QaContainer>;
  ASSETS: { fetch(request: Request): Promise<Response> };
  DB: {
    prepare(sql: string): { run(): Promise<{ success: boolean; meta: { changes: number } }> };
  };
  JWT_SECRET: string;
  DEMO_PASSWORD: string;
  CF_API_TOKEN: string;
  CF_ACCOUNT_ID: string;
  D1_DATABASE_ID: string;
  CHAT_MODEL?: string;
  CHAT_FALLBACK_MODEL?: string;
}

interface ScheduledEvent {
  cron: string;
  scheduledTime: number;
}

const PORT = 8000;
// Instance size is chosen at start() (durable_object policy): a running
// container keeps its startup size until it sleeps (10-min idle timeout).
const INSTANCE = "standard-4"; // 4 vCPU / 12 GiB / 20 GB: largest predefined size (R5.S5 perf attempt)
// Keep-warm cron pings every 5 min in business hours; 10 min idle timeout keeps
// the instance warm between pings and scales to zero outside hours (R6.S2).
const INACTIVITY_TIMEOUT_MS = 10 * 60 * 1000;
const RETENTION_CRON = "15 3 * * *";

export class QaContainer extends DurableObject<Env> {
  private starting: Promise<void> | undefined;

  constructor(ctx: DurableObjectState, env: Env) {
    super(ctx, env);
    const container = ctx.container;
    if (container?.running) {
      // Restore the idle timeout after a DO restart while the container runs.
      void ctx.blockConcurrencyWhile(() =>
        container.setInactivityTimeout(INACTIVITY_TIMEOUT_MS),
      );
    }
  }

  async fetch(request: Request): Promise<Response> {
    // Concurrent requests share one startup + readiness check.
    this.starting ??= this.startAndWaitForPort().finally(() => {
      this.starting = undefined;
    });
    await this.starting;

    const url = new URL(request.url);
    url.protocol = "http:";
    url.host = "container";
    const forwarded = new Request(url, request);
    forwarded.headers.delete("host");
    return this.ctx.container!.getTcpPort(PORT).fetch(forwarded);
  }

  private async startAndWaitForPort(): Promise<void> {
    const container = this.ctx.container!;
    // Roll out instance-size changes: with the durable_object policy a running
    // container keeps its startup size, so restart it when the desired size
    // changes (otherwise a size bump never applies during keep-warm hours).
    if (container.running) {
      const started = await this.ctx.storage.get<string>("instance");
      if (started !== INSTANCE) {
        await container.destroy(`instance size change ${started} -> ${INSTANCE}`);
      }
    }
    if (!container.running) {
      const env: Record<string, string> = {
        JWT_SECRET: this.env.JWT_SECRET,
        DEMO_PASSWORD: this.env.DEMO_PASSWORD,
        CF_API_TOKEN: this.env.CF_API_TOKEN,
        CF_ACCOUNT_ID: this.env.CF_ACCOUNT_ID,
        D1_DATABASE_ID: this.env.D1_DATABASE_ID,
      };
      if (this.env.CHAT_MODEL) env.CHAT_MODEL = this.env.CHAT_MODEL;
      if (this.env.CHAT_FALLBACK_MODEL) env.CHAT_FALLBACK_MODEL = this.env.CHAT_FALLBACK_MODEL;
      container.start({
        image: container.images.base,
        instance: INSTANCE,
        enableInternet: true, // the app calls Workers AI + D1 REST over HTTPS
        env,
      });
      console.log(JSON.stringify({ event: "container_start", instance: INSTANCE }));
      await this.ctx.storage.put("instance", INSTANCE);
    }
    await container.setInactivityTimeout(INACTIVITY_TIMEOUT_MS);

    // running != ready: probe /health until the FastAPI app answers.
    const port = container.getTcpPort(PORT);
    for (let attempt = 0; attempt < 100; attempt++) {
      try {
        const response = await port.fetch("http://container/health", {
          signal: AbortSignal.timeout(1000),
        });
        await response.body?.cancel();
        if (response.ok) return;
      } catch {
        // Port not listening yet - retry the readiness probe only.
      }
      await new Promise((resolve) => setTimeout(resolve, 200));
    }
    throw new Error(`Container did not become ready on port ${PORT}`);
  }
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const { pathname } = new URL(request.url);
    if (pathname === "/health" || pathname.startsWith("/api/")) {
      return env.QA_CONTAINER.getByName("singleton").fetch(request);
    }
    return env.ASSETS.fetch(request);
  },

  async scheduled(event: ScheduledEvent, env: Env, ctx: ExecutionContext): Promise<void> {
    if (event.cron === RETENTION_CRON) {
      await retention.scheduled(event, env, ctx);
      return;
    }
    // Keep-warm / 07:55 pre-warm: a /health request starts the container if it
    // slept and resets the idle timeout (R6.S2 business-hours warmth).
    const res = await env.QA_CONTAINER.getByName("singleton").fetch(
      new Request("http://container/health"),
    );
    await res.body?.cancel();
    console.log(JSON.stringify({ event: "keep_warm", cron: event.cron, status: res.status }));
  },
} satisfies ExportedHandler<Env>;