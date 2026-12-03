import { useMemo, useRef, useState } from "react";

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
  const panelRef = useRef(null);

  const current = useMemo(() => dates.find((d) => d.id === selectedDate), [dates, selectedDate]);
  const inc = (id) => setQty((q) => ({ ...q, [id]: Math.min((q[id] || 0) + 1, 10) }));
  const dec = (id) => setQty((q) => ({ ...q, [id]: Math.max((q[id] || 0) - 1, 0) }));

  const handleSelectDate = (id) => {
    setSelectedDate((cur) => (cur === id ? null : id));
  };

  // Cart item schema MUST match what /checkout.html reads:
  // {day, sector, ticket, unit, qty}
  const items = useMemo(() => {
    const out = [];
    for (const d of dates) {
      for (const t of d.tickets) {
        const c = qty[t.id] || 0;
        if (c > 0) {
          out.push({
            day: d.label,
            sector: d.sector || `Camarote ${name}`,
            ticket: t.label,
            unit: t.price,
            qty: c,
          });
        }
      }
    }
    return out;
  }, [qty, dates, name]);

  const total = items.reduce((s, i) => s + (i.unit || 0) * (i.qty || 0), 0);
  const canContinue = items.length > 0;

  const handleContinue = () => {
    if (!canContinue) return;
    try {
      // Event meta is propagated through the funnel so checkout/pagamento/etc.
      // display "Rio Carnaval 2027 — Magia Sem Fim" and the backend receives
      // the correct event info in the order.
      const eventMeta = {
        slug: `camarote-${slug}`,
        title: "Rio Carnaval 2027",
        subtitle: "Magia Sem Fim",
        venue: `Camarote ${name} — Sapucaí`,
        poster: "/rir-images/rio-carnaval-mapa.webp",
      };
      localStorage.setItem(
        "dr_cart",
        JSON.stringify({
          items,
          total,
          savedAt: Date.now(),
          source: `camarote-${slug}`,
          event_meta: eventMeta,
        })
      );
      // Reset previous insurance/delivery/order from any older funnel run.
      localStorage.removeItem("dr_insurance");
      localStorage.removeItem("dr_order_backend_id");
      localStorage.removeItem("dr_order_id");
    } catch (_) {}
    window.location.href = "/checkout";
  };

  const ph = placeholderText || { title: "Escolha uma data disponível", hint: "Escolha uma data da lista para ver seus ingressos." };

  // Reusable ticket panel content (used both on desktop right panel and
  // inline below the active card on mobile).
  const renderTicketContent = (dateObj) => (
    <>
      <h2 style={{ margin: 0, fontSize: 18, fontWeight: 700, color: "#1a1a1a" }}>{dateObj.label}</h2>
      {dateObj.sector && (
        <div style={{ marginTop: 18, padding: "10px 14px", background: "#f7f8fb", borderRadius: 6, display: "inline-flex", alignItems: "center", gap: 10, fontSize: 13 }}>
          <strong style={{ color: "#1a1a1a" }}>{dateObj.sector.split("·")[0].trim()}</strong>
          {dateObj.sector.includes("·") && <span style={{ color: "#5e6473" }}>· {dateObj.sector.split("·")[1].trim()}</span>}
        </div>
      )}
      <div style={{ marginTop: 22 }}>
        {dateObj.tickets.map((t) => (
          <div key={t.id} className="cl-ticket-row">
            <div style={{ fontSize: 14, color: "#1a1a1a" }}>{t.label}</div>
            <div className="cl-ticket-right">
              <div className="cl-ticket-price">{BRL(t.price)}</div>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                <button
                  onClick={() => dec(t.id)}
                  data-testid={`dec-${t.id}`}
                  className="cl-qty-btn"
                  style={{ width: 44, height: 44, borderRadius: 4, border: "1px solid #c7cbd4", background: "#fff", color: "#5e6473", fontSize: 20, cursor: "pointer", lineHeight: 1 }}
                  aria-label="Diminuir"
                >−</button>
                <span data-testid={`qty-${t.id}`} style={{ minWidth: 20, textAlign: "center", fontSize: 15, fontWeight: 600 }}>{qty[t.id] || 0}</span>
                <button
                  onClick={() => inc(t.id)}
                  data-testid={`inc-${t.id}`}
                  className="cl-qty-btn"
                  style={{ width: 44, height: 44, borderRadius: 4, border: "1px solid #c7cbd4", background: "#fff", color: "#5e6473", fontSize: 20, cursor: "pointer", lineHeight: 1 }}
                  aria-label="Aumentar"
                >+</button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </>
  );

  return (
    <div style={{ minHeight: "100vh", background: "#f1f3f8", fontFamily: '"Averta","Mulish","Helvetica Neue",Arial,sans-serif' }}>
      <style>{`
        .cl-grid { display: grid; grid-template-columns: 380px 1fr; gap: 24px; align-items: start; }
        .cl-bottom-bar { padding: 14px 24px; }
        .cl-continue { min-width: 180px; padding: 14px 28px; }
        .cl-ticket-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 14px 0; border-bottom: 1px solid #eef0f4; }
        .cl-ticket-right { display: flex; align-items: center; gap: 20px; }
        .cl-ticket-price { font-size: 14px; color: #1a1a1a; font-weight: 600; min-width: 110px; text-align: right; }
        .cl-header-nav { display: flex; gap: 24px; font-size: 14px; }
        .cl-summary-total { white-space: nowrap; }
        @media (max-width: 860px) {
          .cl-grid { grid-template-columns: 1fr; gap: 16px; }
          .cl-bottom-bar { padding: 10px 14px; }
          .cl-continue { min-width: 0; padding: 12px 18px; font-size: 14px; min-height: 44px; }
          /* No mobile: esconde painel direito e mostra painel inline embaixo do card ativo */
          .cl-right-panel { display: none !important; }
          .cl-inline-panel { display: block; }
          .cl-date-card { margin-bottom: 0 !important; border-radius: 8px 8px 0 0 !important; }
          .cl-date-card.not-active { margin-bottom: 10px !important; border-radius: 8px !important; }
          .cl-inline-panel-inner { background: #fff; border: 2px solid #024DDF; border-top: 0; border-radius: 0 0 8px 8px; padding: 18px 16px; margin-bottom: 10px; animation: cl-slide-down .2s ease; }
          @keyframes cl-slide-down { from { opacity: 0; transform: translateY(-4px); } to { opacity: 1; transform: translateY(0); } }
        }
        @media (min-width: 861px) {
          .cl-inline-panel { display: none !important; }
        }
        @media (max-width: 480px) {
          .cl-ticket-row { flex-wrap: wrap; }
          .cl-ticket-right { width: 100%; justify-content: space-between; }
          .cl-ticket-price { min-width: 0; text-align: left; }
          .cl-header-nav { gap: 10px; font-size: 12px; padding: 6px 8px; min-height: 44px; display: inline-flex; align-items: center; }
          .cl-bottom-bar { gap: 8px !important; }
          .cl-bottom-bar > div:first-child { gap: 10px !important; font-size: 12px !important; }
          .cl-summary-total { font-size: 13px !important; }
        }
      `}</style>
      {/* Header */}
      <header style={{ background: "#024DDF", color: "#fff", padding: "14px 24px", display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12, flexWrap: "wrap" }}>
        <a href="/" style={{ color: "#fff", fontSize: 22, fontWeight: 800, fontStyle: "italic", textDecoration: "none" }} data-testid={`${slug}-home-link`}>ticketmaster</a>
        <nav className="cl-header-nav">
          <a href="#" onClick={(e) => e.preventDefault()} style={{ color: "#fff", textDecoration: "none" }}>Suporte ao Fã</a>
          <a href="#" onClick={(e) => e.preventDefault()} style={{ color: "#fff", textDecoration: "none" }}>Entrar / Cadastre-se</a>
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
        <div className="cl-grid">
          {/* Dates list */}
          <aside>
            {dates.map((d) => {
              const active = d.id === selectedDate;
              return (
                <div key={d.id}>
                  <button
                    onClick={() => handleSelectDate(d.id)}
                    data-testid={`date-${d.id}`}
                    className={`cl-date-card ${active ? "active" : "not-active"}`}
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
                        transform: active ? "rotate(45deg)" : "none",
                        transition: "transform .15s ease",
                      }}
                    >+</span>
                  </button>
                  {active && (
                    <div className="cl-inline-panel" data-testid={`inline-panel-${d.id}`}>
                      <div className="cl-inline-panel-inner">
                        {renderTicketContent(d)}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </aside>

          {/* Right panel (desktop only — hidden on mobile via .cl-right-panel) */}
          <section ref={panelRef} className="cl-right-panel" style={{ background: "#fff", borderRadius: 8, padding: "24px 28px", minHeight: 320, scrollMarginTop: 80 }}>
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
              renderTicketContent(current)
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
        className="cl-bottom-bar"
        style={{
          position: "fixed",
          left: 0, right: 0, bottom: 0,
          background: "#fff",
          borderTop: "1px solid #e4e6ec",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 12,
          boxShadow: "0 -2px 10px rgba(0,0,0,.05)",
          zIndex: 10,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 18, fontSize: 14 }}>
          <div>
            <div style={{ fontSize: 12, color: "#5e6473" }}>Ingressos selecionados</div>
            <div data-testid="summary-qty" style={{ fontWeight: 700, color: "#1a1a1a" }}>
              {items.reduce((s, i) => s + (i.qty || 0), 0)}
            </div>
          </div>
          <div>
            <div style={{ fontSize: 12, color: "#5e6473" }}>Total</div>
            <div data-testid="summary-total" className="cl-summary-total" style={{ fontWeight: 700, color: "#1a1a1a" }}>{BRL(total)}</div>
          </div>
        </div>
        <button
          onClick={handleContinue}
          disabled={!canContinue}
          data-testid={`${slug}-continue`}
          className="cl-continue"
          style={{
            background: canContinue ? "#024DDF" : "#c7cbd4",
            color: "#fff",
            border: 0,
            borderRadius: 6,
            fontWeight: 700,
            fontSize: 15,
            letterSpacing: 0.5,
            cursor: canContinue ? "pointer" : "not-allowed",
          }}
        >
          Continuar
        </button>
      </div>
    </div>
  );
}
