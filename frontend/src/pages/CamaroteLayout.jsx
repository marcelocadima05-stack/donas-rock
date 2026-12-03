import { useMemo, useState } from "react";

const BRL = (n) =>
  "R$ " + Number(n).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

/**
 * Shared layout for a per-camarote page.
 * Props:
 *  - name: "Allegria" | "Aura" ...
 *  - slug: used in cart + testids
 *  - hero: { title, subtitle, tagline, bg } — optional overrides
 *  - dates: [{ id, label, subtitle, sector, tickets:[{id,label,price}] }]
 *  - info: ReactNode — big descriptive block rendered below the selector
 *  - placeholderText: { title, hint }
 */
export default function CamaroteLayout({ name, slug, hero, dates, info, placeholderText }) {
  const [selectedDate, setSelectedDate] = useState(null);
  const [qty, setQty] = useState({});

  const current = useMemo(() => dates.find((d) => d.id === selectedDate), [dates, selectedDate]);
  const inc = (id) => setQty((q) => ({ ...q, [id]: Math.min((q[id] || 0) + 1, 10) }));
  const dec = (id) => setQty((q) => ({ ...q, [id]: Math.max((q[id] || 0) - 1, 0) }));

  const items = useMemo(() => {
    const out = [];
    for (const d of dates) {
      for (const t of d.tickets) {
        const c = qty[t.id] || 0;
        if (c > 0) {
          out.push({
            id: `${d.id}:${t.id}`,
            event: `Camarote ${name}`,
            date: d.label,
            section: d.sector || "",
            label: t.label,
            price: t.price,
            qty: c,
            subtotal: t.price * c,
          });
        }
      }
    }
    return out;
  }, [qty, dates, name]);

  const total = items.reduce((s, i) => s + i.subtotal, 0);
  const canContinue = items.length > 0;

  const handleContinue = () => {
    if (!canContinue) return;
    try {
      localStorage.setItem(
        "dr_cart",
        JSON.stringify({ items, total, savedAt: Date.now(), source: `camarote-${slug}` })
      );
    } catch (_) {}
    window.location.href = "/checkout";
  };

  const ph = placeholderText || { title: "Escolha uma data disponível", hint: "Escolha uma data da lista para ver seus ingressos." };

  return (
    <div style={{ minHeight: "100vh", background: "#f1f3f8", fontFamily: '"Averta","Mulish","Helvetica Neue",Arial,sans-serif' }}>
      {/* Header */}
      <header style={{ background: "#024DDF", color: "#fff", padding: "14px 24px", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <a href="/" style={{ color: "#fff", fontSize: 22, fontWeight: 800, fontStyle: "italic", textDecoration: "none" }} data-testid={`${slug}-home-link`}>ticketmaster</a>
        <nav style={{ display: "flex", gap: 24, fontSize: 14 }}>
          <a href="javascript:void(0)" style={{ color: "#fff", textDecoration: "none" }}>Suporte ao Fã</a>
          <a href="javascript:void(0)" style={{ color: "#fff", textDecoration: "none" }}>Entrar / Cadastre-se</a>
        </nav>
      </header>

      {/* Hero */}
      <section
        style={{
          background: hero.image
            ? `url("${hero.image}") center/cover no-repeat, #0a0a0a`
            : hero.bg || "radial-gradient(ellipse at center, #3a2805 0%, #0a0a0a 70%)",
          color: "#fff",
          aspectRatio: hero.image ? "1948 / 690" : "auto",
          padding: hero.image ? 0 : "60px 24px",
          textAlign: "center",
          borderBottom: "1px solid #0b0b0b",
        }}
        data-testid={`${slug}-hero`}
        aria-label={hero.image ? `Camarote ${name}` : undefined}
      >
        {!hero.image && (
          <>
            <h1 style={{ fontFamily: "'Cinzel', serif", fontSize: 72, letterSpacing: 6, margin: 0, color: hero.titleColor || "#f5d070", lineHeight: 1.05 }}>
              {hero.title}
            </h1>
            <div style={{ fontSize: 56, color: hero.titleColor || "#f5d070", letterSpacing: 8, fontFamily: "'Cinzel', serif", marginTop: 4 }}>2027</div>
            {hero.subtitle && <div style={{ marginTop: 18, letterSpacing: 4, fontSize: 13, color: hero.subColor || "#d8bf84" }}>{hero.subtitle}</div>}
            {hero.tagline && <div style={{ marginTop: 4, letterSpacing: 2, fontSize: 11, color: hero.subColor || "#a99060" }}>{hero.tagline}</div>}
          </>
        )}
      </section>

      {/* Selector */}
      <div style={{ maxWidth: 1180, margin: "0 auto", padding: "32px 24px 160px" }}>
        <div style={{ display: "grid", gridTemplateColumns: "380px 1fr", gap: 24, alignItems: "start" }}>
          {/* Dates list */}
          <aside>
            {dates.map((d) => {
              const active = d.id === selectedDate;
              return (
                <button
                  key={d.id}
                  onClick={() => setSelectedDate(d.id)}
                  data-testid={`date-${d.id}`}
                  style={{
                    width: "100%",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 12,
                    background: "#fff",
                    border: active ? "2px solid #024DDF" : "1px solid #e4e6ec",
                    borderRadius: 8,
                    padding: "14px 16px",
                    marginBottom: 10,
                    textAlign: "left",
                    cursor: "pointer",
                    transition: "border-color .15s ease, box-shadow .15s ease",
                    boxShadow: active ? "0 0 0 3px rgba(2,77,223,.08)" : "none",
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 700, fontSize: 14, color: "#1a1a1a", lineHeight: 1.3 }}>{d.label}</div>
                    {d.subtitle && <div style={{ fontSize: 12, color: "#666", marginTop: 2 }}>{d.subtitle}</div>}
                  </div>
                  <span
                    aria-hidden
                    style={{
                      width: 28, height: 28, borderRadius: "50%",
                      border: "1px solid #c7cbd4", display: "grid", placeItems: "center",
                      color: "#5e6473", fontSize: 18, flex: "0 0 auto",
                    }}
                  >+</span>
                </button>
              );
            })}
          </aside>

          {/* Right panel */}
          <section style={{ background: "#fff", borderRadius: 8, padding: "24px 28px", minHeight: 320 }}>
            {!current ? (
              <div data-testid="empty-state" style={{ display: "grid", placeItems: "center", minHeight: 280, textAlign: "center", color: "#5e6473" }}>
                <div>
                  <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#024DDF" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" style={{ margin: "0 auto 14px" }}>
                    <rect x="3" y="4" width="18" height="18" rx="2" />
                    <path d="M16 2v4M8 2v4M3 10h18" />
                  </svg>
                  <div style={{ fontSize: 17, fontWeight: 700, color: "#1a1a1a", marginBottom: 6 }}>{ph.title}</div>
                  <div style={{ fontSize: 13 }}>{ph.hint}</div>
                </div>
              </div>
            ) : (
              <>
                <h2 style={{ margin: 0, fontSize: 18, fontWeight: 700, color: "#1a1a1a" }}>{current.label}</h2>

                {current.sector && (
                  <div style={{ marginTop: 18, padding: "10px 14px", background: "#f7f8fb", borderRadius: 6, display: "inline-flex", alignItems: "center", gap: 10, fontSize: 13 }}>
                    <strong style={{ color: "#1a1a1a" }}>{current.sector.split("·")[0].trim()}</strong>
                    {current.sector.includes("·") && <span style={{ color: "#5e6473" }}>· {current.sector.split("·")[1].trim()}</span>}
                  </div>
                )}

                <div style={{ marginTop: 22 }}>
                  {current.tickets.map((t) => (
                    <div
                      key={t.id}
                      style={{
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "space-between",
                        padding: "14px 0",
                        borderBottom: "1px solid #eef0f4",
                      }}
                    >
                      <div style={{ fontSize: 14, color: "#1a1a1a" }}>{t.label}</div>
                      <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
                        <div style={{ fontSize: 14, color: "#1a1a1a", fontWeight: 600, minWidth: 110, textAlign: "right" }}>{BRL(t.price)}</div>
                        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                          <button
                            onClick={() => dec(t.id)}
                            data-testid={`dec-${t.id}`}
                            style={{ width: 32, height: 32, borderRadius: 4, border: "1px solid #c7cbd4", background: "#fff", color: "#5e6473", fontSize: 18, cursor: "pointer", lineHeight: 1 }}
                            aria-label="Diminuir"
                          >−</button>
                          <span data-testid={`qty-${t.id}`} style={{ minWidth: 20, textAlign: "center", fontSize: 15, fontWeight: 600 }}>{qty[t.id] || 0}</span>
                          <button
                            onClick={() => inc(t.id)}
                            data-testid={`inc-${t.id}`}
                            style={{ width: 32, height: 32, borderRadius: 4, border: "1px solid #c7cbd4", background: "#fff", color: "#5e6473", fontSize: 18, cursor: "pointer", lineHeight: 1 }}
                            aria-label="Aumentar"
                          >+</button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </>
            )}
          </section>
        </div>

        {/* Info section */}
        {info && (
          <article data-testid={`${slug}-info`} style={{ marginTop: 40, color: "#1a1a1a", lineHeight: 1.7, fontSize: 15 }}>
            {info}
          </article>
        )}
      </div>

      {/* Bottom summary bar */}
      <div
        style={{
          position: "fixed",
          left: 0, right: 0, bottom: 0,
          background: "#fff",
          borderTop: "1px solid #e4e6ec",
          padding: "14px 24px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          boxShadow: "0 -2px 10px rgba(0,0,0,.05)",
          zIndex: 10,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 18, fontSize: 14 }}>
          <div>
            <div style={{ fontSize: 12, color: "#5e6473" }}>Ingressos selecionados</div>
            <div data-testid="summary-qty" style={{ fontWeight: 700, color: "#1a1a1a" }}>
              {items.reduce((s, i) => s + i.qty, 0)}
            </div>
          </div>
          <div>
            <div style={{ fontSize: 12, color: "#5e6473" }}>Total</div>
            <div data-testid="summary-total" style={{ fontWeight: 700, color: "#1a1a1a" }}>{BRL(total)}</div>
          </div>
        </div>
        <button
          onClick={handleContinue}
          disabled={!canContinue}
          data-testid={`${slug}-continue`}
          style={{
            background: canContinue ? "#024DDF" : "#c7cbd4",
            color: "#fff",
            border: 0,
            padding: "14px 28px",
            borderRadius: 6,
            fontWeight: 700,
            fontSize: 15,
            letterSpacing: 0.5,
            cursor: canContinue ? "pointer" : "not-allowed",
            minWidth: 180,
          }}
        >
          Continuar
        </button>
      </div>
    </div>
  );
}
