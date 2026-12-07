import CamaroteLayout from "./CamaroteLayout";

const SETORES = [
  { slug: "pista-premium", label: "Pista Premium", inteira: 690, meia: 345 },
  { slug: "cadeira-inferior", label: "Cadeira Inferior", inteira: 590, meia: 295 },
  { slug: "cadeira-superior", label: "Cadeira Superior", inteira: 560, meia: 280 },
  { slug: "pista", label: "Pista", inteira: 390, meia: 195 },
  { slug: "arquibancada", label: "Arquibancada", inteira: 350, meia: 175 },
  { slug: "upgrade", label: "Upgrade Entrada Antecipada", inteira: 500, meia: null },
];

function ticketsFor(dateId) {
  const tickets = [];
  SETORES.forEach((s) => {
    tickets.push({ id: `mb-${dateId}-${s.slug}-inteira`, label: `${s.label} — Inteira`, price: s.inteira });
    if (s.meia) tickets.push({ id: `mb-${dateId}-${s.slug}-meia`, label: `${s.label} — Meia-entrada`, price: s.meia });
  });
  return tickets;
}

const DATES = [
  { id: "mb-24-09", label: "24.09.27 | Sexta-feira | Venda Geral", subtitle: "Datas extras — Estádio MorumBIS", sector: "Estádio MorumBIS · São Paulo", tickets: ticketsFor("24-09") },
  { id: "mb-26-09", label: "26.09.27 | Domingo | Venda Geral", subtitle: "Datas extras — Estádio MorumBIS", sector: "Estádio MorumBIS · São Paulo", tickets: ticketsFor("26-09") },
  { id: "mb-30-09", label: "30.09.27 | Quinta-feira | Venda Geral", subtitle: "Datas extras — Estádio MorumBIS", sector: "Estádio MorumBIS · São Paulo", tickets: ticketsFor("30-09") },
  { id: "mb-02-10", label: "02.10.27 | Sábado | Venda Geral", subtitle: "Datas extras — Estádio MorumBIS", sector: "Estádio MorumBIS · São Paulo", tickets: ticketsFor("02-10") },
];

const INFO = (
  <>
    <h3 style={{ marginTop: 0, fontSize: 18, letterSpacing: 2 }}>SANDY &amp; JUNIOR — NADA É POR ACASO</h3>
    <p>Datas extras da residência <strong>Sandy &amp; Junior — Nada É Por Acaso</strong> no <strong>Estádio MorumBIS</strong>, em São Paulo.</p>

    <h3 style={{ marginTop: 32, fontSize: 18, letterSpacing: 2 }}>INFORMAÇÕES IMPORTANTES</h3>
    <ul style={{ margin: "4px 0 0 0", paddingLeft: 20, lineHeight: 1.9 }}>
      <li>Classificação: 16 anos. Menores de 05 a 15 anos, apenas acompanhados dos pais ou responsáveis legais.</li>
      <li>Ingressos exclusivamente digitais — ativação obrigatória no aplicativo Quentro, usando o mesmo e-mail da compra.</li>
      <li>Meia-entrada: comprovação obrigatória no momento da compra e da entrada no evento.</li>
      <li>Limite de 6 ingressos por CPF por data, sendo no máximo 2 meia-entrada.</li>
      <li>Compra segura e garantida somente através dos canais oficiais. Não compre de terceiros.</li>
    </ul>

    <h3 style={{ marginTop: 32, fontSize: 18, letterSpacing: 2 }}>LOCAL</h3>
    <p><strong>Estádio MorumBIS</strong> — Praça Padre Manoel da Nóbrega, s/n, Morumbi, São Paulo - SP.</p>
    <p style={{ marginTop: 16 }}><strong>Início das Vendas:</strong> 09/12/2026 às 10h em www.ticketmaster.com.br.</p>
    <p><strong>Para compras online:</strong> parcelamento em até 6x sem juros e de 7x a 12x com juros.</p>
  </>
);

export default function SandyJuniorMorumbis() {
  return (
    <CamaroteLayout
      name="Sandy e Junior — Estádio MorumBIS"
      slug="sandy-junior-morumbis"
      hero={{
        image: "https://images.unsplash.com/photo-1470229722913-7c0e2dbbafd3?crop=entropy&cs=srgb&fm=jpg&q=85",
      }}
      dates={DATES}
      info={INFO}
    />
  );
}
