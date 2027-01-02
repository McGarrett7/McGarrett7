// Profile views counter for README.md, running on Cloudflare Workers with one row in a D1 database.
// GET /hit.svg  adds one view and answers with an empty 1 x 1 picture (only GitHub's image proxy is counted).
// GET /count    answers {"views": number} without counting; scripts/views.py reads it for the banner.
// Nothing about the visitors is stored.
const PIXEL = '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>';
const FRESH = { "Cache-Control": "no-cache, no-store, must-revalidate, max-age=0", "Expires": "0", "Pragma": "no-cache" };

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (request.method !== "GET") return new Response("Method not allowed", { status: 405 });

    if (pathname === "/hit.svg") {
      if ((request.headers.get("User-Agent") || "").startsWith("github-camo")) {
        try {
          await env.DB.prepare("UPDATE counter SET views = views + 1 WHERE id = 1").run();
        } catch (error) {
          console.error(error); // the picture is sent anyway, so the README never shows a broken image
        }
      }
      return new Response(PIXEL, { headers: { ...FRESH, "Content-Type": "image/svg+xml" } });
    }

    if (pathname === "/count") {
      const row = await env.DB.prepare("SELECT views FROM counter WHERE id = 1").first();
      return Response.json({ views: row.views }, { headers: FRESH });
    }
    return new Response("Not found", { status: 404 });
  },
};
