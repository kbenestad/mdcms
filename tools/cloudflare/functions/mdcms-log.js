// Cloudflare Pages Function receiver for MD-CMS page-view logging
// (`log-url:` in config.yml). Writes each POSTed JSON record as one row
// to the D1 table `pageviews` (schema.sql). Same rules as
// tools/log_receiver.py: records of 4 KB or less, each field cut to 500
// characters, no IP address stored.
//
// Put this file at functions/mdcms-log.js in the Pages project. It answers
// https://<your-site>/mdcms-log. Bind the D1 database as `DB`.

const FIELDS = ["time", "site", "page", "folder", "section", "category", "session"];
const MAX_BODY = 4096;

export async function onRequestPost({ request, env }) {
  const length = Number(request.headers.get("content-length") || 0);
  if (length > MAX_BODY) return new Response(null, { status: 413 });
  const body = await request.text();
  if (!body || body.length > MAX_BODY) return new Response(null, { status: 413 });

  let rec;
  try {
    rec = JSON.parse(body);
  } catch {
    return new Response(null, { status: 400 });
  }
  if (!rec || typeof rec !== "object" || Array.isArray(rec) || !rec.page) {
    return new Response(null, { status: 400 });
  }

  const row = FIELDS.map((k) => String(rec[k] ?? "").slice(0, 500));
  await env.DB.prepare(
    `INSERT INTO pageviews (${FIELDS.join(", ")}) VALUES (?, ?, ?, ?, ?, ?, ?)`
  ).bind(...row).run();
  return new Response(null, { status: 204 });
}
