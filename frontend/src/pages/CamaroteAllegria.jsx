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
  const [selectedDate, setSelectedDate] = useState(null);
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
            {!current ? (
              <div data-testid="empty-state" style={{ display: "grid", placeItems: "center", minHeight: 280, textAlign: "center", color: "#5e6473" }}>
                <div>
                  <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#024DDF" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" style={{ margin: "0 auto 14px" }}>
                    <rect x="3" y="4" width="18" height="18" rx="2" />
                    <path d="M16 2v4M8 2v4M3 10h18" />
                  </svg>
                  <div style={{ fontSize: 17, fontWeight: 700, color: "#1a1a1a", marginBottom: 6 }}>Escolha uma data disponível</div>
                  <div style={{ fontSize: 13 }}>Escolha uma data da lista para ver seus ingressos.</div>
                </div>
              </div>
            ) : (
              <>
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
              </>
            )}
          </section>
        </div>

        {/* Info section */}
        <article data-testid="allegria-info" style={{ marginTop: 40, color: "#1a1a1a", lineHeight: 1.7, fontSize: 15 }}>
          <p>O <strong>Camarote Allegria 2027</strong> é o ponto alto do <strong>Carnaval!</strong> Com uma estrutura que foge do comum, uma frisa ampla e uma vista privilegiada da Avenida, para você curtir cada momento dos desfiles sem interrupção, com direito a open bar e open food premium.</p>
          <p>Além de tudo isso, o Camarote Allegria é famoso por atrair um dos públicos mais animados da Sapucaí e tem a programação mais intensa da Avenida. Uma allegria sem fim com 7 dias de festas: <strong>30/01, 06/02, 07/02, 08/02, 09/02, 10/02 e 13/02 de 2027</strong>.</p>
          <p>Localizado no Setor 11 da Marquês de Sapucaí, se você quer viver o melhor do Carnaval, o Camarote Allegria 2027 é o lugar certo!</p>
          <p><strong>Te esperamos para viver uma allegria sem fim.</strong></p>

          <div style={{ marginTop: 24 }}>
            <p><strong>Rio de Janeiro</strong></p>
            <p><strong>Datas:</strong> 30/01, 06, 07, 08, 09, 10 e 13 de fevereiro de 2027.</p>
            <p><strong>Horário de Abertura do Camarote:</strong> 30/01 — 18h às 4h; 06/02 — 20h; 07/02 — 20h; 08/02 — 20h; 09/02 — 20h; 10/02 — 15h; 13/02 — 20h.</p>
            <p><strong>Local:</strong> Sambódromo da Marquês de Sapucaí — Setor 11</p>
            <p><strong>Endereço:</strong> R. Marquês de Sapucaí — Santo Cristo, Rio de Janeiro — RJ, 20220-007.</p>
            <p><strong>Classificação:</strong> 18 anos</p>
            <p><strong>Taxa de Serviço Online:</strong> Sem taxa.</p>
            <p><strong>Limite de ingressos por CPF:</strong> 04</p>
            <p><strong>Pré Venda:</strong> <span style={{ textDecoration: "line-through", color: "#999" }}>23/07/2026 às 12h00</span> ESGOTADO</p>
            <p><strong>Venda Geral:</strong> 11/08/2026 às 12h00</p>
            <p><strong>Para compras online:</strong> Cartões de Crédito em até 6x, sendo as 2 primeiras parcelas sem juros e PIX.</p>
          </div>

          <h3 style={{ marginTop: 32, fontSize: 18, letterSpacing: 2 }}>LINE-UP</h3>
          <div style={{ marginTop: 12 }}>
            <p><strong>• 30/01 — Sábado Pré · Viva Sapucaí</strong><br/>Belo, Felipe Lima, Ric Rulie, DJ Marie Bouret, Lucce, Allegria Takeover, Anthony, Saraiv.</p>
            <p><strong>• 06/02 — Sábado · Imensidão de Allegria</strong><br/>Péricles, Buchecha, Julio Sereno, CKTO B2B Ber Grups, Murillo Carvalho, Sarah Leonel, Allegria Takeover, Matheus Fonseca.</p>
            <p><strong>• 07/02 — Domingo · Allegria, Confete e Serpentina</strong><br/>MAZ, Banca Eva, Syon Trio, Gigga, GAL, Caue Ramos, Ulas, Davini, Allegria Takeover, Matheus Fonseca.</p>
            <p><strong>• 08/02 — Segunda · Explosão de Allegria</strong><br/>João Gomes, Ludmilla, Léo Foguete, Gigga, Marina Diniz, Sarah Leonel, Marcelino Brabo, Matheus Fonseca, Allegria Takeover.</p>
            <p><strong>• 09/02 — Terça · Brilhante Allegria Eterna</strong><br/>Jorge & Mateus, Felipe Amorim, Bruna Lennon, ETTA, LS, Lucce, Allegria Takeover, Bloco das Gaúchas DJ Set.</p>
            <p><strong>• 10/02 — Quarta · Feijoajay</strong><br/>Clayton & Romário, Matheus Fernandes, Thiago Martins, Gigga, Marcelo Botelho, Ulas, Lucce, Forbes, Marina Diniz, Brunetta, Allegria Takeover.</p>
            <p><strong>• 13/02 — Campeãs · Allegria Infinitha</strong><br/>Nattan, Thiaguinho, Pedro Sampaio, Lucce, Canoa DJ's, Baile do Ed, Matheus Fonseca, Allegria Takeover, ETTA, Arca de Noé DJ Set.</p>
          </div>

          <h3 style={{ marginTop: 32, fontSize: 18 }}>Outras Informações</h3>
          <div style={{ marginTop: 12, fontSize: 14 }}>
            <p>O convite é pessoal, nominal e intransferível. Não sendo permitida a transferência após sua compra.</p>
            <p>O convite possui cadastramento obrigatório da biometria facial do participante. O credenciamento e a troca da sua camisa só poderão ser feitos no Meeting Point após a validação da biometria cadastrada no aplicativo Quentro. Não é permitida a retirada por terceiros.</p>
            <p>O(a) Cliente declara ter ciência de que a entrada em cada dia do evento se dará mediante o uso simultâneo da camisa com cor específica e identificação individual de acesso. O uso da camisa de acordo com as regras de customização é imprescindível e obrigatório durante toda a permanência no camarote.</p>
            <p>Ao participar do evento, você expressa autorização à empresa realizadora a promover a utilização de sua imagem em peças publicitárias e/ou promocionais vinculadas ao Camarote Allegria, bem como em suas páginas na internet e redes sociais (Facebook, Instagram, entre outras).</p>
            <p>O serviço de open food pode variar de acordo com a data do evento.</p>
            <p>O evento é aberto e está sujeito às condições climáticas.</p>
            <p>É expressamente proibido o retorno ao evento após a saída.</p>
            <p>Evento permitido somente para maiores de 18 anos.</p>
            <p>Não nos responsabilizamos por custos de hospedagem.</p>
            <p>A Ticketmaster é a única plataforma oficial de vendas. Não nos responsabilizamos por convites adquiridos em outro local.</p>
            <p>Não será permitida, sob qualquer hipótese, a solicitação ou efetivação de cancelamento, estorno ou reembolso de ingressos no dia de realização do evento.</p>
            <p>Os ingressos para compras online serão exclusivamente em formato digital e estarão disponíveis 30 dias antes do evento. Enviaremos ao e-mail de cadastro dos compradores a disponibilidade dos ingressos no app Quentro.</p>
          </div>
        </article>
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
