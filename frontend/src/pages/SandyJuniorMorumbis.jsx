import CamaroteLayout from "./CamaroteLayout";
import SetoresPrecos from "../components/SetoresPrecos";
import DetalhesVenda from "../components/DetalhesVenda";

const SETORES = [
  { slug: "pista-premium", label: "Pista Premium", inteira: 690, feeInteira: 138, meia: 345, feeMeia: 69 },
  { slug: "cadeira-inferior", label: "Cadeira Inferior", inteira: 590, feeInteira: 118, meia: 295, feeMeia: 59 },
  { slug: "cadeira-superior", label: "Cadeira Superior", inteira: 560, feeInteira: 112, meia: 280, feeMeia: 56 },
  { slug: "pista", label: "Pista", inteira: 390, feeInteira: 78, meia: 195, feeMeia: 39 },
  { slug: "arquibancada", label: "Arquibancada", inteira: 350, feeInteira: 70, meia: 175, feeMeia: 35 },
  { slug: "upgrade", label: "Upgrade Entrada Antecipada", inteira: 500, feeInteira: 100, meia: null, feeMeia: null },
  { slug: "open-bar", label: "Pacote Open Bar", inteira: 1450, feeInteira: 138, meia: 1105, feeMeia: 69 },
];

function ticketsFor(dateId) {
  const tickets = [];
  SETORES.forEach((s) => {
    tickets.push({ id: `mb-${dateId}-${s.slug}-inteira`, label: `${s.label} — Inteira`, price: s.inteira, fee: s.feeInteira });
    if (s.meia) tickets.push({ id: `mb-${dateId}-${s.slug}-meia`, label: `${s.label} — Meia-entrada`, price: s.meia, fee: s.feeMeia });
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

const ONLINE_ROWS = [
  { sector: "Pista Premium", rows: [
    { tipo: "Inteira", valor: "R$ 690,00", taxa: "R$ 138,00", total: "R$ 828,00" },
    { tipo: "Meia-Entrada", valor: "R$ 345,00", taxa: "R$ 69,00", total: "R$ 414,00" },
  ] },
  { sector: "Pista", rows: [
    { tipo: "Inteira", valor: "R$ 390,00", taxa: "R$ 78,00", total: "R$ 468,00" },
    { tipo: "Meia-Entrada", valor: "R$ 195,00", taxa: "R$ 39,00", total: "R$ 234,00" },
  ] },
  { sector: "Arquibancada", rows: [
    { tipo: "Inteira", valor: "R$ 350,00", taxa: "R$ 70,00", total: "R$ 420,00" },
    { tipo: "Meia-Entrada", valor: "R$ 175,00", taxa: "R$ 35,00", total: "R$ 210,00" },
  ] },
  { sector: "Cadeira Inferior", rows: [
    { tipo: "Inteira", valor: "R$ 590,00", taxa: "R$ 118,00", total: "R$ 708,00" },
    { tipo: "Meia-Entrada", valor: "R$ 295,00", taxa: "R$ 59,00", total: "R$ 354,00" },
  ] },
  { sector: "Cadeira Superior", rows: [
    { tipo: "Inteira", valor: "R$ 560,00", taxa: "R$ 112,00", total: "R$ 672,00" },
    { tipo: "Meia-Entrada", valor: "R$ 280,00", taxa: "R$ 56,00", total: "R$ 336,00" },
  ] },
  { sector: "Upgrade Entrada Antecipada", rows: [
    { tipo: "Inteira", valor: "R$ 500,00", taxa: "R$ 100,00", total: "R$ 600,00" },
    { tipo: "Meia-Entrada", valor: "N/A", taxa: "N/A", total: "N/A" },
  ] },
  { sector: "Pacote Open Bar", rows: [
    { tipo: "Inteira", valor: "R$ 1.450,00", taxa: "R$ 138,00", total: "R$ 1.588,00" },
    { tipo: "Meia-Entrada", valor: "R$ 1.105,00", taxa: "R$ 69,00", total: "R$ 1.174,00" },
  ] },
];

const CAPACITY_ROWS = [
  { setor: "Pista Premium", capacidade: "12.000", meia: "4.800" },
  { setor: "Pista", capacidade: "17.000", meia: "6.800" },
  { setor: "Arquibancada", capacidade: "22.031", meia: "8.812" },
  { setor: "Cadeira Inferior", capacidade: "2.670", meia: "1.068" },
  { setor: "Cadeira Superior", capacidade: "10.015", meia: "4.006" },
  { setor: "Upgrade Entrada Antecipada", capacidade: "1.000", meia: "-" },
  { setor: "Pacote Open Bar", capacidade: "1.000", meia: "400" },
];

const OPEN_BAR = {
  inteira: "R$ 1.450,00 (Ingresso R$ 690,00 + Pacote R$ 760,00) + Taxa de Serviço R$ 138,00 = Total R$ 1.588,00",
  meia: "R$ 1.105,00 (Ingresso R$ 345,00 + Pacote R$ 760,00) + Taxa de Serviço R$ 69,00 = Total R$ 1.174,00",
};

const PRICE_CHART = (
  <>
    <SetoresPrecos
      testId="setores-precos-morumbis"
      datesText="24, 26 e 30 de Setembro e 02 de Outubro"
      city="São Paulo"
      venue="Estádio MorumBIS"
      mapImage="/sandy-junior/mapa-morumbis.png"
      mapAlt="Mapa ilustrativo do Estádio MorumBIS"
      footnote="*Upgrade - Sem ingresso"
      rows={[
        { label: "Arquibancada", inteira: 350, meia: 175, color: "#9b30ff" },
        { label: "Pista", inteira: 390, meia: 195, color: "#19f0e8" },
        { label: "Cadeira Superior", inteira: 560, meia: 280, color: "#f6a62a" },
        { label: "Cadeira Inferior", inteira: 590, meia: 295, color: "#e8261c" },
        { label: "Pista Premium", inteira: 690, meia: 345, color: "#024DDF" },
        { label: "Upgrade Entrada Antecipada*", inteira: 500, meia: null, color: "#024DDF" },
      ]}
    />
    <div style={{ marginTop: 28 }}>
      <DetalhesVenda
        testId="detalhes-venda-morumbis"
        onlineRows={ONLINE_ROWS}
        capacityRows={CAPACITY_ROWS}
        openBar={OPEN_BAR}
      />
    </div>
  </>
);

export default function SandyJuniorMorumbis() {
  return (
    <CamaroteLayout
      name="Sandy e Junior — Estádio MorumBIS"
      slug="sandy-junior-morumbis"
      variant="accordion"
      venueLabel="Estádio MorumBIS — São Paulo"
      eventTitle="Sandy e Junior — Nada É Por Acaso"
      hero={{
        image: "/sandy-junior/banner-sj.gif",
      }}
      dates={DATES}
      priceChart={PRICE_CHART}
      info={INFO}
    />
  );
}
