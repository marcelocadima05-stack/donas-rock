import { useMemo, useState } from "react";

const DATES = [
  {
    id: "30-01-2027",
    label: "Camarote Allegria | 30/01/2027 | Sábado",
    subtitle: "Viva Sapucaí",
    tickets: [
      { id: "fem-30", label: "Feminino | Lote 2", price: 1240 },
      { id: "mas-30", label: "Masculino | Lote 2", price: 1440 },
    ],
  },
  {
    id: "06-02-2027",
    label: "Camarote Allegria | 06/02/2027 | Sábado",
    subtitle: "Imensidão de Allegria",
    tickets: [
      { id: "fem-06", label: "Feminino | Lote 2", price: 2140 },
      { id: "mas-06", label: "Masculino | Lote 3", price: 2640 },
    ],
  },
  {
    id: "07-02-2027",
    label: "Camarote Allegria | 07/02/2027 | Domingo",
    subtitle: "Allegria, Confete e Serpentina",
    tickets: [
      { id: "fem-07", label: "Feminino | Lote 2", price: 4040 },
      { id: "mas-07", label: "Masculino | Lote 2", price: 4540 },
    ],
  },
  {
    id: "08-02-2027",
    label: "Camarote Allegria | 08/02/2027 | Segunda-Feira",
    subtitle: "Explosão de Allegria",
    tickets: [
      { id: "fem-08", label: "Feminino | Lote 3", price: 4340 },
      { id: "mas-08", label: "Masculino | Lote 3", price: 5040 },
    ],
  },
  {
    id: "09-02-2027",
    label: "Camarote Allegria | 09/02/2027 | Terça-Feira",
    subtitle: "Brilhante Allegria Eterna",
    tickets: [
      { id: "fem-09", label: "Feminino | Lote 2", price: 4040 },
      { id: "mas-09", label: "Masculino | Lote 2", price: 4540 },
    ],
  },
  {
    id: "10-02-2027",
    label: "Camarote Allegria | 10/02/2027 | Quarta-Feira",
    subtitle: "Feijoajay",
    tickets: [
      { id: "fem-10", label: "Feminino | Lote 2", price: 1740 },
      { id: "mas-10", label: "Masculino | Lote 3", price: 2540 },
    ],
  },
  {
    id: "13-02-2027",
    label: "Camarote Allegria | 13/02/2027 | Sábado Campeãs",
    subtitle: "Allegria Infinitha",
    tickets: [
      { id: "fem-13", label: "Feminino | Lote 3", price: 4640 },
      { id: "mas-13", label: "Masculino | Lote 4", price: 5940 },
    ],
  },
];

const BRL = (n) =>
  "R$ " + Number(n).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export default function CamaroteAllegria() {
  const [selectedDate, setSelectedDate] = useState(DATES[0].id);
  const [qty, setQty] = useState({}); // {ticketId: count}

  const current = useMemo(() => DATES.find((d) => d.id === selectedDate), [selectedDate]);

  const inc = (id) => setQty((q) => ({ ...q, [id]: Math.min((q[id] || 0) + 1, 10) }));
  const dec = (id) => setQty((q) => ({ ...q, [id]: Math.max((q[id] || 0) - 1, 0) }));

  const items = useMemo(() => {
    const out = [];
    for (const d of DATES) {
      for (const t of d.tickets) {
        const c = qty[t.id] || 0;
        if (c > 0) {
          out.push({
            id: `${d.id}:${t.id}`,
            event: "Camarote Allegria",
            date: d.label,
            section: "Setor 11 · Lugar livre",
            label: t.label,
            price: t.price,
            qty: c,
            subtotal: t.price * c,
          });
        }
      }
    }
    return out;
  }, [qty]);

  const total = items.reduce((s, i) => s + i.subtotal, 0);
  const canContinue = items.length > 0;

  const handleContinue = () => {
    if (!canContinue) return;
    try {
      localStorage.setItem(
        "dr_cart",
        JSON.stringify({ items, total, savedAt: Date.now(), source: "camarote-allegria" })
      );
    } catch (_) {}
    window.location.href = "/checkout";
  };

  return (
    <div style={{ minHeight: "100vh", background: "#f1f3f8", fontFamily: '"Averta","Mulish","Helvetica Neue",Arial,sans-serif' }}>
      {/* Header */}
      <header style={{ background: "#024DDF", color: "#fff", padding: "14px 24px", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <a href="/" style={{ color: "#fff", fontSize: 22, fontWeight: 800, fontStyle: "italic", textDecoration: "none" }} data-testid="allegria-home-link">ticketmaster</a>
        <nav style={{ display: "flex", gap: 24, fontSize: 14 }}>
          <a href="javascript:void(0)" style={{ color: "#fff", textDecoration: "none" }}>Suporte ao Fã</a>
          <a href="javascript:void(0)" style={{ color: "#fff", textDecoration: "none" }}>Entrar / Cadastre-se</a>
        </nav>
      </header>

      {/* Hero */}
      <section
        style={{
          background: "radial-gradient(ellipse at center, #3a2805 0%, #0a0a0a 70%)",
          color: "#fff",
          padding: "60px 24px",
          textAlign: "center",
          borderBottom: "1px solid #0b0b0b",
        }}
      >
        <h1 style={{ fontFamily: "'Cinzel', serif", fontSize: 72, letterSpacing: 6, margin: 0, color: "#f5d070", lineHeight: 1.05 }}>
          ALLEGRIA
        </h1>
        <div style={{ fontSize: 56, color: "#f5d070", letterSpacing: 8, fontFamily: "'Cinzel', serif", marginTop: 4 }}>2027</div>
        <div style={{ marginTop: 18, letterSpacing: 4, fontSize: 13, color: "#d8bf84" }}>— CAMAROTE SAPUCAÍ —</div>
        <div style={{ marginTop: 4, letterSpacing: 2, fontSize: 11, color: "#a99060" }}>RIO DE JANEIRO</div>
      </section>

      {/* Selector */}
      <div style={{ maxWidth: 1180, margin: "0 auto", padding: "32px 24px 160px" }}>
        <div style={{ background: "#fff", borderRadius: 8, boxShadow: "0 1px 2px rgba(0,0,0,.06)", padding: "20px 24px", marginBottom: 18, color: "#024DDF", fontSize: 14 }}>
          Tem um código? Digite aqui
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "380px 1fr", gap: 24, alignItems: "start" }}>
          {/* Dates list */}
          <aside>
            {DATES.map((d) => {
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
                    <div style={{ fontSize: 12, color: "#666", marginTop: 2 }}>{d.subtitle}</div>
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
            <h2 style={{ margin: 0, fontSize: 18, fontWeight: 700, color: "#1a1a1a" }}>{current.label}</h2>

            <div style={{ marginTop: 18, padding: "10px 14px", background: "#f7f8fb", borderRadius: 6, display: "inline-flex", alignItems: "center", gap: 10, fontSize: 13 }}>
              <strong style={{ color: "#1a1a1a" }}>Setor 11</strong>
              <span style={{ color: "#5e6473" }}>· Lugar livre</span>
            </div>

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
          </section>
        </div>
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
          data-testid="allegria-continue"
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
