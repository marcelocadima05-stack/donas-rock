/**
 * Quadro "Setores e Preços" no mesmo visual do material oficial do evento:
 * faixa azul com o nome do artista + datas/local, tabela de setores com
 * Inteira / Meia-entrada e o mapa ilustrativo do local à direita.
 *
 * Usado abaixo do seletor de valores nas páginas de data/setor
 * (ex.: /sandy-junior/nubank-parque e /sandy-junior/morumbis).
 */
const BRL = (v) =>
  `R$ ${Number(v).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

export default function SetoresPrecos({
  title = "SANDY E JUNIOR",
  badge = "DATAS EXTRAS",
  datesText,
  city,
  venue,
  rows = [],
  mapImage,
  mapAlt = "Mapa ilustrativo do local",
  footnote,
  testId = "setores-precos",
}) {
  return (
    <section className="sp-card" data-testid={testId}>
      <style>{`
        .sp-card{background:#fff;border:1px solid #e4e6ec;border-radius:10px;overflow:hidden;
          font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;}
        .sp-head{background:#024DDF;color:#fff;display:flex;align-items:center;justify-content:space-between;
          gap:20px;padding:22px 28px;flex-wrap:wrap;}
        .sp-title{font-size:clamp(26px,3.4vw,42px);font-weight:800;letter-spacing:.5px;margin:0;line-height:1;}
        .sp-head-right{text-align:right;font-size:15px;line-height:1.35;}
        .sp-badge{display:inline-block;background:#fff;color:#024DDF;font-size:10px;font-weight:800;
          letter-spacing:.8px;border-radius:999px;padding:5px 12px;margin-right:10px;vertical-align:middle;}
        .sp-dates{display:inline-block;font-weight:600;font-size:clamp(14px,1.5vw,19px);vertical-align:middle;}
        .sp-place{opacity:.92;font-size:14px;margin-top:2px;}
        .sp-body{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:28px;padding:26px 28px 18px;}
        .sp-h3{color:#024DDF;font-size:20px;font-weight:800;letter-spacing:.4px;margin:0 0 16px;}
        .sp-table{width:100%;border-collapse:collapse;}
        .sp-table th{color:#024DDF;font-size:15px;font-weight:700;text-align:left;padding:0 8px 8px 0;
          border-bottom:2px solid #024DDF;white-space:nowrap;}
        .sp-table th.num,.sp-table td.num{text-align:left;}
        .sp-table td{padding:13px 8px 13px 0;border-bottom:1px solid #eceef3;font-size:15px;color:#1a1a1a;}
        .sp-table tr:last-child td{border-bottom:0;}
        .sp-sector{display:flex;align-items:center;gap:12px;font-weight:500;}
        .sp-swatch{width:30px;height:16px;border-radius:2px;flex:0 0 auto;display:inline-block;}
        .sp-price{font-weight:700;white-space:nowrap;}
        .sp-note{font-size:12px;color:#5e6473;font-weight:600;margin-top:12px;}
        .sp-map{display:grid;place-items:center;}
        .sp-map img{width:100%;max-width:420px;height:auto;display:block;}
        .sp-foot{display:flex;align-items:center;justify-content:space-between;gap:16px;
          padding:4px 28px 22px;}
        .sp-brand{color:#024DDF;font-style:italic;font-weight:800;font-size:22px;letter-spacing:-.5px;}
        .sp-illus{font-size:10px;letter-spacing:.6px;color:#6b7280;font-weight:700;}
        @media (max-width: 860px){
          .sp-body{grid-template-columns:1fr;gap:22px;padding:20px 18px 14px;}
          .sp-head{padding:18px 18px;}
          .sp-head-right{text-align:left;}
          .sp-foot{padding:0 18px 18px;}
          .sp-table td,.sp-table th{font-size:13px;}
          .sp-swatch{width:22px;height:13px;}
        }
      `}</style>

      <header className="sp-head">
        <h2 className="sp-title">{title}</h2>
        <div className="sp-head-right">
          <div>
            {badge && <span className="sp-badge">{badge}</span>}
            <span className="sp-dates">{datesText}</span>
          </div>
          <div className="sp-place">
            {city}
            <br />
            {venue}
          </div>
        </div>
      </header>

      <div className="sp-body">
        <div>
          <h3 className="sp-h3">SETORES E PREÇOS</h3>
          <table className="sp-table">
            <thead>
              <tr>
                <th>Setor</th>
                <th className="num">Inteira</th>
                <th className="num">Meia-entrada</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.label}>
                  <td>
                    <span className="sp-sector">
                      <span className="sp-swatch" style={{ background: r.color }} aria-hidden />
                      {r.label}
                    </span>
                  </td>
                  <td className="num sp-price">{BRL(r.inteira)}</td>
                  <td className="num sp-price">{r.meia ? BRL(r.meia) : "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {footnote && <div className="sp-note">{footnote}</div>}
        </div>

        <div className="sp-map">
          {mapImage && <img src={mapImage} alt={mapAlt} loading="lazy" />}
        </div>
      </div>

      <div className="sp-foot">
        <span className="sp-brand">ticketmaster</span>
      </div>
    </section>
  );
}
