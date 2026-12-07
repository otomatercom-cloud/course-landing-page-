import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Script from "next/script";
import type { CSSProperties } from "react";
import LeadForm from "../components/LeadForm";
import { getLanding, imgUrl, type Item } from "@/lib/odoo";

type Params = { params: Promise<{ slug: string }> };

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { slug } = await params;
  const data = await getLanding(slug).catch(() => null);
  if (!data) return { title: "Not found" };
  return { title: data.page.meta_title, description: data.page.meta_description };
}

function Heading({ eyebrow, title }: { eyebrow?: string; title: string }) {
  return (
    <div className="sec-head">
      {eyebrow && <span className="eyebrow">{eyebrow}</span>}
      <h2>{title}</h2>
    </div>
  );
}

export default async function LandingPage({ params }: Params) {
  const { slug } = await params;
  const data = await getLanding(slug);
  if (!data) notFound();
  const { page: p, items, syllabus, faqs } = data;
  const list = (k: string): Item[] => items[k] ?? [];
  const careers = list("career");
  const careerGroups = Array.from(new Set(careers.map((c) => c.group || "Careers")));
  const theme = { "--primary": p.primary, "--accent": p.accent } as CSSProperties;
  const waLink = p.whatsapp ? `https://wa.me/${p.whatsapp}` : "";

  return (
    <div style={theme}>
      {p.gtm && (
        <Script id="gtm" strategy="afterInteractive">{`(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','${p.gtm}');`}</Script>
      )}
      {p.ga && (
        <>
          <Script src={`https://www.googletagmanager.com/gtag/js?id=${p.ga}`} strategy="afterInteractive" />
          <Script id="ga" strategy="afterInteractive">{`window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','${p.ga}');`}</Script>
        </>
      )}
      {p.pixel && (
        <Script id="fbq" strategy="afterInteractive">{`!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','${p.pixel}');fbq('track','PageView');`}</Script>
      )}

      <header className="nav">
        <div className="wrap nav-in">
          <a href="#top" className="brand">
            {p.logo && <img src={imgUrl(p.logo)} alt={p.institution} />}
            <span>{p.institution}</span>
          </a>
          <nav className="nav-links">
            {syllabus.length > 0 && <a href="#syllabus">Syllabus</a>}
            {list("route").length > 0 && <a href="#route">Course route</a>}
            {list("fee").length > 0 && <a href="#fees">Fees</a>}
            {faqs.length > 0 && <a href="#faq">FAQ</a>}
            <a href="#enquire" className="btn small">{p.cta_label}</a>
          </nav>
        </div>
      </header>

      <section className="hero" id="top">
        <div className="wrap hero-in">
          <div className="hero-copy">
            {list("badge").length > 0 && (
              <div className="chips">
                {list("badge").map((b, i) => (
                  <span key={i} className="chip">{b.title}{b.value ? ` · ${b.value}` : ""}</span>
                ))}
              </div>
            )}
            <h1>{p.course_title}</h1>
            {p.tagline && <p className="tagline">{p.tagline}</p>}
            {p.subtitle && <p className="sub">{p.subtitle}</p>}
            <a href="#enquire" className="btn">{p.cta_label}</a>
            {p.hero_image && <img className="hero-img" src={imgUrl(p.hero_image)} alt={p.course_title} />}
          </div>
          <LeadForm slug={p.slug} title={p.form_title} button={p.form_button} thankYou={p.thank_you} id="enquire" />
        </div>
      </section>

      {list("stat").length > 0 && (
        <section className="stats">
          <div className="wrap stats-in">
            {list("stat").map((s, i) => (
              <div key={i}><strong>{s.value}</strong><span>{s.title}</span></div>
            ))}
          </div>
        </section>
      )}

      {list("feature").length > 0 && (
        <section className="sec">
          <div className="wrap">
            <Heading eyebrow={p.institution} title="Why learn with us" />
            <div className="grid3">
              {list("feature").map((f, i) => (
                <div className="card" key={i}>
                  {f.image ? <img className="card-img" src={imgUrl(f.image)} alt="" /> : <div className="ico">{f.icon || "★"}</div>}
                  <h3>{f.title}</h3>
                  <p>{f.description}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {list("route").length > 0 && (
        <section className="sec alt" id="route">
          <div className="wrap">
            <Heading eyebrow="Your path" title="Course route" />
            <ol className="timeline">
              {list("route").map((r, i) => (
                <li key={i}>
                  <span className="dot">{i + 1}</span>
                  <div><h3>{r.title}</h3><b>{r.value}</b>{r.description && <p>{r.description}</p>}</div>
                </li>
              ))}
            </ol>
            {list("exam_window").length > 0 && (
              <div className="windows">
                <h3>Exam windows</h3>
                <div className="chips">
                  {list("exam_window").map((w, i) => (
                    <span className="chip solid" key={i}>{w.title}: {w.value}</span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </section>
      )}

      {syllabus.length > 0 && (
        <section className="sec" id="syllabus">
          <div className="wrap">
            <Heading eyebrow="What you will study" title="Syllabus" />
            <div className="grid2">
              {syllabus.map((s, i) => (
                <details className="acc" key={i} open={i === 0}>
                  <summary>{s.title}</summary>
                  {s.description && <p>{s.description}</p>}
                  <ul>{s.topics.map((t, j) => <li key={j}>{t}</li>)}</ul>
                </details>
              ))}
            </div>
          </div>
        </section>
      )}

      {(list("eligibility").length > 0 || list("skill").length > 0) && (
        <section className="sec alt">
          <div className="wrap grid2">
            {list("eligibility").length > 0 && (
              <div>
                <Heading title="Eligibility" />
                <ul className="ticks">
                  {list("eligibility").map((e, i) => (
                    <li key={i}><b>{e.title}</b>{e.description && <span>{e.description}</span>}</li>
                  ))}
                </ul>
              </div>
            )}
            {list("skill").length > 0 && (
              <div>
                <Heading title="Skills you build" />
                <div className="chips">{list("skill").map((s, i) => <span className="chip solid" key={i}>{s.title}</span>)}</div>
              </div>
            )}
          </div>
        </section>
      )}

      {(list("salary").length > 0 || careers.length > 0) && (
        <section className="sec">
          <div className="wrap">
            <Heading eyebrow="Career" title="The potential is limitless" />
            {list("salary").length > 0 && (
              <div className="salary">
                {list("salary").map((s, i) => (<div key={i}><strong>{s.value}</strong><span>{s.title}</span></div>))}
              </div>
            )}
            {careers.length > 0 && (
              <div className="grid2">
                {careerGroups.map((g) => (
                  <div className="card" key={g}>
                    <h3>{g}</h3>
                    <ul className="ticks">{careers.filter((c) => (c.group || "Careers") === g).map((c, i) => <li key={i}><b>{c.title}</b></li>)}</ul>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>
      )}

      {list("employer").length > 0 && (
        <section className="sec alt">
          <div className="wrap">
            <Heading title="Where our learners work" />
            <div className="logos">
              {list("employer").map((e, i) => e.image
                ? <img key={i} src={imgUrl(e.image)} alt={e.title} />
                : <span key={i} className="chip solid">{e.title}</span>)}
            </div>
          </div>
        </section>
      )}

      {list("fee").length > 0 && (
        <section className="sec" id="fees">
          <div className="wrap">
            <Heading eyebrow="Investment" title="Fees" />
            <div className="grid3">
              {list("fee").map((f, i) => (
                <div className="card" key={i}><h3>{f.title}</h3><p className="price">{f.value}</p><p>{f.description}</p></div>
              ))}
            </div>
          </div>
        </section>
      )}

      {list("testimonial").length > 0 && (
        <section className="sec alt">
          <div className="wrap">
            <Heading eyebrow="Success stories" title="What our students say" />
            <div className="grid3">
              {list("testimonial").map((t, i) => (
                <figure className="card quote" key={i}>
                  <blockquote>{t.description}</blockquote>
                  <figcaption>
                    {t.image && <img src={imgUrl(t.image)} alt={t.title} />}
                    <span><b>{t.title}</b>{t.value && <em>{t.value}</em>}</span>
                  </figcaption>
                </figure>
              ))}
            </div>
          </div>
        </section>
      )}

      {faqs.length > 0 && (
        <section className="sec" id="faq">
          <div className="wrap narrow">
            <Heading eyebrow="Questions" title="Frequently asked" />
            {faqs.map((f, i) => (<details className="acc" key={i}><summary>{f.question}</summary><p>{f.answer}</p></details>))}
          </div>
        </section>
      )}

      <section className="cta">
        <div className="wrap">
          <h2>Ready to start your {p.course_title.split("(")[0].trim()} journey?</h2>
          <a href="#enquire" className="btn">{p.cta_label}</a>
        </div>
      </section>

      <footer className="foot">
        <div className="wrap foot-in">
          <div>
            <h4>{p.institution}</h4>
            {p.institution_tagline && <p>{p.institution_tagline}</p>}
            {p.address && <p className="pre">{p.address}</p>}
          </div>
          {list("campus").length > 0 && (
            <div>
              <h4>Branches</h4>
              {list("campus").map((c, i) => (<p key={i}><b>{c.title}</b>{c.value ? ` · ${c.value}` : ""}{c.description ? <><br />{c.description}</> : null}</p>))}
            </div>
          )}
          <div>
            <h4>Contact</h4>
            {p.phone && <p><a href={`tel:${p.phone.replace(/\s/g, "")}`}>{p.phone}</a></p>}
            {p.email && <p><a href={`mailto:${p.email}`}>{p.email}</a></p>}
            {p.website && <p><a href={p.website}>{p.website}</a></p>}
          </div>
        </div>
        <p className="copy">{p.footer_note || `© ${new Date().getFullYear()} ${p.institution}`}</p>
      </footer>

      {waLink && <a className="wa" href={waLink} aria-label="Chat on WhatsApp">WhatsApp</a>}
    </div>
  );
}
