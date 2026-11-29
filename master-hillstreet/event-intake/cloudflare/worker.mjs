import inventory from "../../config/projects.json";

const projectByRepo = new Map(inventory.projects.map(({ repository, slug }) => [repository, slug]));
const maxBodyBytes = 256 * 1024;
const encoder = new TextEncoder();
const decoder = new TextDecoder("utf-8", { fatal: true });

export function classifyPush(payload, enabledProjects) {
  const project = projectByRepo.get(payload?.repository?.full_name);
  if (!project || !enabledProjects.has(project)) return null;
  if (payload.ref !== "refs/heads/main" || payload.deleted !== false) return null;
  const revision = payload.after;
  if (typeof revision !== "string" || !/^[a-f0-9]{40}$/i.test(revision) || /^0{40}$/.test(revision)) {
    return null;
  }
  return { project, revision: revision.toLowerCase() };
}

async function readBody(request) {
  if (!request.body || Number(request.headers.get("content-length")) > maxBodyBytes) return null;
  const reader = request.body.getReader();
  const chunks = [];
  let length = 0;
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      length += value.byteLength;
      if (length > maxBodyBytes) {
        await reader.cancel();
        return null;
      }
      chunks.push(value);
    }
  } finally {
    reader.releaseLock();
  }
  const body = new Uint8Array(length);
  let offset = 0;
  for (const chunk of chunks) {
    body.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return body;
}

async function verified(secret, signature, body) {
  const key = await crypto.subtle.importKey(
    "raw", encoder.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["verify"],
  );
  const received = Uint8Array.from(signature.slice(7).match(/../g), byte => parseInt(byte, 16));
  return crypto.subtle.verify("HMAC", key, received, body);
}

const reply = (status, result) => Response.json(
  { status: result, executed: false },
  { status, headers: { "Cache-Control": "no-store" } },
);

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== "/webhooks/github") return reply(404, "not_found");
    if (request.method !== "POST") return reply(405, "method_not_allowed");
    if (env.INTAKE_ENABLED !== "true") return reply(503, "intake_disabled");
    const signature = request.headers.get("x-hub-signature-256");
    if (!signature || !/^sha256=[a-f0-9]{64}$/i.test(signature)) return reply(401, "unauthorized");
    const delivery = request.headers.get("x-github-delivery");
    if (!delivery || !/^[a-z0-9_-]{8,128}$/i.test(delivery)) return reply(400, "invalid_delivery");

    let body;
    let payload;
    try {
      body = await readBody(request);
      if (!body) return reply(413, "payload_too_large");
      payload = JSON.parse(decoder.decode(body));
    } catch {
      return reply(400, "invalid_payload");
    }

    const project = projectByRepo.get(payload?.repository?.full_name);
    const enabled = new Set((env.ENABLED_PROJECTS ?? "").split(",").map(value => value.trim()));
    if (!project || !enabled.has(project)) return reply(401, "unauthorized");
    const secretName = "GITHUB_SECRET_" + project.toUpperCase().replaceAll("-", "_");
    const secret = env[secretName];
    if (!secret || !await verified(secret, signature, body)) return reply(401, "unauthorized");

    const event = request.headers.get("x-github-event");
    if (event === "ping") return reply(200, "pong");
    if (event !== "push") return reply(200, "ignored");
    const job = classifyPush(payload, enabled);
    if (!job) return reply(200, "ignored");

    try {
      const result = await env.RUNNER_DB.prepare(
        "INSERT INTO runner_jobs (delivery_id, project, revision, received_at) VALUES (?, ?, ?, ?) " +
        "ON CONFLICT DO NOTHING",
      ).bind(delivery.toLowerCase(), job.project, job.revision, Date.now()).run();
      return result.meta.changes === 1 ? reply(202, "queued") : reply(200, "duplicate");
    } catch {
      return reply(503, "queue_unavailable");
    }
  },
};
