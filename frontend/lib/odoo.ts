export type Item = {
  title: string;
  value: string;
  description: string;
  group: string;
  icon: string;
  image: string;
};

export type PageInfo = {
  slug: string;
  institution: string;
  institution_tagline: string;
  logo: string;
  hero_image: string;
  course_title: string;
  tagline: string;
  subtitle: string;
  cta_label: string;
  form_title: string;
  form_button: string;
  thank_you: string;
  primary: string;
  accent: string;
  phone: string;
  whatsapp: string;
  email: string;
  address: string;
  website: string;
  footer_note: string;
  meta_title: string;
  meta_description: string;
  pixel: string;
  gtm: string;
  ga: string;
};

export type LandingData = {
  page: PageInfo;
  items: Record<string, Item[]>;
  syllabus: { title: string; description: string; topics: string[] }[];
  faqs: { question: string; answer: string }[];
};

export const ODOO_BASE = (process.env.ODOO_BASE_URL ?? "http://127.0.0.1:8069").replace(/\/$/, "");

export function odooHeaders(): Record<string, string> {
  const key = process.env.ODOO_PUBLIC_KEY ?? "";
  return key ? { "X-Otm-Key": key } : {};
}

export async function getLanding(slug: string): Promise<LandingData | null> {
  const res = await fetch(`${ODOO_BASE}/otm_course/api/page/${encodeURIComponent(slug)}`, {
    headers: odooHeaders(),
    next: { revalidate: 60 },
  });
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`Odoo responded ${res.status}`);
  const json = (await res.json()) as { ok: boolean; data?: LandingData };
  return json.ok && json.data ? json.data : null;
}

/** Odoo returns image paths like "img/item/3/image?v=1"; serve them through our BFF. */
export function imgUrl(path: string): string {
  return path ? `/api/${path}` : "";
}
