import CamaroteLayout from "./CamaroteLayout";

const SETORES = [
  { slug: "pista-premium", label: "Pista Premium", inteira: 690, meia: 345 },
  { slug: "cadeira-inferior", label: "Cadeira Inferior", inteira: 590, meia: 295 },
  { slug: "pista", label: "Pista", inteira: 390, meia: 195 },
  { slug: "cadeira-superior", label: "Cadeira Superior", inteira: 350, meia: 175 },
  { slug: "upgrade", label: "Upgrade Entrada Antecipada", inteira: 500, meia: null },
];

function ticketsFor(dateId) {
  const tickets = [];
  SETORES.forEach((s) => {
    tickets.push({ id: `np-${dateId}-${s.slug}-inteira`, label: `${s.label} — Inteira`, price: s.inteira });
    if (s.meia) tickets.push({ id: `np-${dateId}-${s.slug}-meia`, label: `${s.label} — Meia-entrada`, price: s.meia });
  });
  return tickets;
}

const DATES = [
  { id: "np-29-07", label: "29.07.27 | Quinta-feira | Venda Geral", subtitle: "Datas extras — Nubank Parque", sector: "Nubank Parque · São Paulo", tickets: ticketsFor("29-07") },
  { id: "np-31-07", label: "31.07.27 | Sábado | Venda Geral", subtitle: "Datas extras — Nubank Parque", sector: "Nubank Parque · São Paulo", tickets: ticketsFor("31-07") },
];

const INFO = (
  <>
    <h3 style={{ marginTop: 0, fontSize: 18, letterSpacing: 2 }}>SANDY &amp; JUNIOR — NADA É POR ACASO</h3>
    <p>Datas extras da residência <strong>Sandy &amp; Junior — Nada É Por Acaso</strong> no <strong>Nubank Parque</strong>, em São Paulo. Abertura dos portões às 16h, show às 19h30.</p>

    <h3 style={{ marginTop: 32, fontSize: 18, letterSpacing: 2 }}>INFORMAÇÕES IMPORTANTES</h3>
    <ul style={{ margin: "4px 0 0 0", paddingLeft: 20, lineHeight: 1.9 }}>
      <li>Classificação: 16 anos. Menores de 05 a 15 anos, apenas acompanhados dos pais ou responsáveis legais.</li>
      <li>Ingressos exclusivamente digitais — ativação obrigatória no aplicativo Quentro, usando o mesmo e-mail da compra.</li>
      <li>Meia-entrada: comprovação obrigatória no momento da compra e da entrada no evento.</li>
      <li>Limite de 6 ingressos por CPF por data, sendo no máximo 2 meia-entrada.</li>
      <li>Compra segura e garantida somente através dos canais oficiais. Não compre de terceiros.</li>
    </ul>

    <h3 style={{ marginTop: 32, fontSize: 18, letterSpacing: 2 }}>LOCAL</h3>
    <p><strong>Nubank Parque</strong> — R. Palestra Itália, 200, Água Branca, São Paulo - SP, CEP 05001-200.</p>
    <p style={{ marginTop: 16 }}><strong>Início das Vendas:</strong> 09/12/2026 às 10h em www.ticketmaster.com.br.</p>
    <p><strong>Para compras online:</strong> parcelamento em até 6x sem juros e de 7x a 12x com juros.</p>
  </>
);

export default function SandyJuniorNubankParque() {
  return (
    <CamaroteLayout
      name="Sandy e Junior — Nubank Parque"
      slug="sandy-junior-nubank-parque"
      hero={{
        image: "https://images.unsplash.com/photo-1510682657356-6ee07db8204b?crop=entropy&cs=srgb&fm=jpg&q=85",
      }}
      dates={DATES}
      info={INFO}
    />
  );
}
