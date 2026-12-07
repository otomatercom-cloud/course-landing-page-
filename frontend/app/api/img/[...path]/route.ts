import { ODOO_BASE } from "@/lib/odoo";

export async function GET(
  _req: Request,
  ctx: { params: Promise<{ path: string[] }> },
) {
  const { path } = await ctx.params;
  const url = new URL(_req.url);
  const upstream = await fetch(`${ODOO_BASE}/otm_course/img/${path.map(encodeURIComponent).join("/")}${url.search}`);
  if (!upstream.ok) return new Response("Not found", { status: 404 });
  return new Response(upstream.body, {
    headers: {
      "Content-Type": upstream.headers.get("content-type") ?? "application/octet-stream",
      "Cache-Control": "public, max-age=3600",
    },
  });
}
