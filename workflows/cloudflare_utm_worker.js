/**
 * Zero-cost Cloudflare Worker + D1 UTM Redirect & Conversion Telemetry Tracker
 * Deploy free on Cloudflare Workers (100,000 req/day free + 5 GB D1 free).
 * Route: go.fabrikt.co/c/:slug -> logs click to D1 & redirects to fabrikt.co
 */
export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Health / stats endpoint for MARKT Bandit optimizer
    if (url.pathname === "/api/stats") {
      const auth = request.headers.get("Authorization");
      if (env.STATS_TOKEN && auth !== `Bearer ${env.STATS_TOKEN}`) {
        return new Response("Unauthorized", { status: 401 });
      }
      const { results } = await env.DB.prepare(
        `SELECT utm_slug, arm_id, channel,
                SUM(CASE WHEN event_type='click' THEN 1 ELSE 0 END) AS clicks,
                SUM(CASE WHEN event_type='signup' THEN 1 ELSE 0 END) AS signups
         FROM utm_events
         WHERE created_at >= datetime('now', '-7 days')
         GROUP BY utm_slug, arm_id, channel`
      ).all();
      return Response.json({ ok: true, results });
    }

    // Conversion webhook (called when fabrikt.co registers a user with utm_content)
    if (url.pathname === "/api/convert" && request.method === "POST") {
      const body = await request.json();
      await env.DB.prepare(
        `INSERT INTO utm_events (utm_slug, arm_id, channel, event_type, created_at)
         VALUES (?, ?, ?, 'signup', datetime('now'))`
      )
        .bind(body.utm_slug || "unknown", body.arm_id || "unknown", body.channel || "unknown")
        .run();
      return Response.json({ ok: true });
    }

    // Short-link click redirect: /c/<slug>?arm=<arm_id>&ch=<channel>&to=<path>
    if (url.pathname.startsWith("/c/")) {
      const slug = url.pathname.slice(3).replace(/[^a-zA-Z0-9_-]/g, "");
      const arm = url.searchParams.get("arm") || "direct";
      const ch = url.searchParams.get("ch") || "social";
      const toPath = url.searchParams.get("to") || "/";

      if (env.DB) {
        await env.DB.prepare(
          `INSERT INTO utm_events (utm_slug, arm_id, channel, event_type, created_at)
           VALUES (?, ?, ?, 'click', datetime('now'))`
        )
          .bind(slug, arm, ch)
          .run();
      }

      const target = new URL(toPath.startsWith("/") ? toPath : "/", "https://fabrikt.co");
      target.searchParams.set("utm_source", ch);
      target.searchParams.set("utm_medium", "markt_auto");
      target.searchParams.set("utm_campaign", arm);
      target.searchParams.set("utm_content", slug);
      return Response.redirect(target.toString(), 302);
    }

    return Response.redirect("https://fabrikt.co", 302);
  },
};
