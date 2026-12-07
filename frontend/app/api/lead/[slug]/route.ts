import { NextResponse } from "next/server";
import { ODOO_BASE, odooHeaders } from "@/lib/odoo";

export async function POST(req: Request, ctx: { params: Promise<{ slug: string }> }) {
  const { slug } = await ctx.params;
  let body: Record<string, unknown>;
  try {
    body = (await req.json()) as Record<string, unknown>;
  } catch {
    return NextResponse.json({ ok: false, error: "bad_json" }, { status: 400 });
  }
  // Odoo only sees this server, so forward the real visitor IP for rate limiting.
  const ip = (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim();
  try {
    const res = await fetch(`${ODOO_BASE}/otm_course/api/lead/${encodeURIComponent(slug)}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...odooHeaders() },
      body: JSON.stringify({ ...body, ip }),
      cache: "no-store",
    });
    const data = await res.json().catch(() => ({ ok: false }));
    return NextResponse.json(data, { status: res.status });
  } catch {
    return NextResponse.json({ ok: false, error: "unreachable" }, { status: 502 });
  }
}
