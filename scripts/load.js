// k6 load ramp (task 9, R6.S1/R5.S5) - run against the DEPLOYED warm URL:
//   k6 run -e BASE_URL=https://<deployed-url> -e TOKEN=<jwt> scripts/load.js
// DEFERRED measurement: the deployed-service evidence (R6.S2 cold start,
// R5.S5 retrieval/ttft/total p95) locks at Checkpoint 13-14 (tasks 13-14).
// This script is the runnable check; CP3 locks only the local rate logic.
//
// Shape: ramp to <=2 rps, hold (20 concurrent SSE streams must stay stable),
// then an over-limit burst (25 arrivals/s) that must produce 429 + Retry-After.
// TTFT/retrieval p95 come from the per-turn traces (task 11) and CF-observed
// cold-start timestamps; k6 here measures total request duration and status.

import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE = __ENV.BASE_URL || 'http://127.0.0.1:8000';
const TOKEN = __ENV.TOKEN || '';

export const options = {
  scenarios: {
    ramp: {
      executor: 'ramping-arrival-rate',
      startRate: 0,
      timeUnit: '1s',
      preAllocatedVUs: 20,
      maxVUs: 30,
      stages: [
        { target: 2, duration: '30s' }, // ramp to <=2 rps
        { target: 2, duration: '60s' }, // hold: 20 streams stable at 2 rps
        { target: 25, duration: '10s' }, // over-limit burst -> 429 + Retry-After
        { target: 0, duration: '10s' },
      ],
    },
  },
  thresholds: {
    http_req_duration: ['p(95)<=10000'], // complete answer p95 <=10 s (R5.S5)
    checks: ['rate>0.95'],
  },
};

export default function () {
  const res = http.post(
    `${BASE}/api/chat`,
    JSON.stringify({ question: 'how do I reset a password?' }),
    {
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${TOKEN}` },
      timeout: '30s',
    },
  );
  if (res.status === 429) {
    check(res, {
      '429 carries Retry-After': (r) => r.headers['Retry-After'] !== undefined,
    });
    sleep(Number(res.headers['Retry-After'] || 1));
    return;
  }
  check(res, {
    'chat 200': (r) => r.status === 200,
    'SSE done event': (r) => r.body && r.body.includes('event: done'),
    'no error event': (r) => r.body && !r.body.includes('event: error'),
  });
}
