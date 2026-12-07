"use client";

import { useEffect, useRef, useState } from "react";

type Props = {
  slug: string;
  title: string;
  button: string;
  thankYou: string;
  id?: string;
};

export default function LeadForm({ slug, title, button, thankYou, id }: Props) {
  const started = useRef(0);
  const [state, setState] = useState<"idle" | "sending" | "done" | "error">("idle");
  const [message, setMessage] = useState("");

  useEffect(() => {
    started.current = Date.now();
  }, []);

  async function onSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = e.currentTarget;
    const fd = new FormData(form);
    const params = new URLSearchParams(window.location.search);
    setState("sending");
    try {
      const res = await fetch(`/api/lead/${encodeURIComponent(slug)}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: fd.get("name"),
          phone: fd.get("phone"),
          email: fd.get("email"),
          place: fd.get("place"),
          qualification: fd.get("qualification"),
          hp: fd.get("hp"),
          elapsed_ms: Date.now() - started.current,
          utm_source: params.get("utm_source"),
          utm_medium: params.get("utm_medium"),
          utm_campaign: params.get("utm_campaign"),
        }),
      });
      const data = (await res.json()) as { ok: boolean; message?: string };
      if (data.ok) {
        setState("done");
        form.reset();
      } else {
        setState("error");
        setMessage(data.message ?? "Something went wrong. Please try again.");
      }
    } catch {
      setState("error");
      setMessage("Network error. Please try again.");
    }
  }

  return (
    <div className="lead-card" id={id}>
      <h3>{title}</h3>
      {state === "done" ? (
        <p className="lead-ok">{thankYou}</p>
      ) : (
        <form onSubmit={onSubmit}>
          <label>
            <span>Full name *</span>
            <input name="name" required maxLength={120} autoComplete="name" />
          </label>
          <label>
            <span>Phone *</span>
            <input name="phone" required type="tel" inputMode="tel" minLength={8} maxLength={20} autoComplete="tel" />
          </label>
          <label>
            <span>Email</span>
            <input name="email" type="email" maxLength={120} autoComplete="email" />
          </label>
          <label>
            <span>Place</span>
            <input name="place" maxLength={120} />
          </label>
          <label>
            <span>Qualification</span>
            <input name="qualification" maxLength={120} />
          </label>
          <input name="hp" tabIndex={-1} autoComplete="off" aria-hidden="true" className="hp" />
          {state === "error" && <p className="lead-err">{message}</p>}
          <button type="submit" disabled={state === "sending"}>
            {state === "sending" ? "Sending..." : button}
          </button>
        </form>
      )}
    </div>
  );
}
