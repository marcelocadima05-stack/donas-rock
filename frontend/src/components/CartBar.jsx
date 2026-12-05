import { useEffect } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useCart } from "../context/CartContext";

const BRL = (n) =>
  "R$ " + Number(n).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

/**
 * Site-wide cart summary bar. Rendered once at the App level (outside the
 * per-page components) so it survives navigation between the Home page and
 * every /camarote/* page — letting a buyer combine tickets from several
 * camarotes into the same purchase without the bar (and the selection)
 * disappearing when they go back to browse another one.
 */
export default function CartBar() {
  const { totalQty, totalValue } = useCart();
  const navigate = useNavigate();
  const location = useLocation();

  const isCamarotePage = location.pathname.startsWith("/camarote/");
  const isHome = location.pathname === "/";
  // On Home only show once something has actually been picked, to avoid
  // clutter for a first-time visitor who hasn't chosen anything yet.
  const visible = isCamarotePage || (isHome && totalQty > 0);

  // Home is rendered inside an iframe (rio-carnaval.html) — tell it to make
  // room at the bottom so our fixed bar doesn't cover its last content.
  useEffect(() => {
    if (!isHome) return;
    const iframe = document.querySelector('[data-testid="home-iframe"]');
    iframe?.contentWindow?.postMessage({ type: "dr-cart-bar-visible", visible }, "*");
  }, [isHome, visible]);

  if (!visible) return null;

  const canContinue = totalQty > 0;

  const handleContinue = () => {
    if (!canContinue) return;
    try {
      // Reset any stale progress from an older/abandoned checkout attempt.
      localStorage.removeItem("dr_insurance");
      localStorage.removeItem("dr_order_backend_id");
      localStorage.removeItem("dr_order_id");
    } catch (_) {}
    navigate("/checkout");
  };

  return (
    <div
      data-testid="global-cart-bar"
      style={{
        position: "fixed",
        left: 0,
        right: 0,
        bottom: 0,
        background: "#fff",
        borderTop: "1px solid #e4e6ec",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        gap: 12,
        padding: "14px 24px",
        boxShadow: "0 -2px 10px rgba(0,0,0,.08)",
        zIndex: 20000,
        fontFamily: '"Averta","Mulish","Helvetica Neue",Arial,sans-serif',
      }}
    >
      <style>{`
        @media (max-width: 480px) {
          [data-testid="global-cart-bar"] { padding: 10px 14px !important; gap: 8px !important; }
          [data-testid="global-cart-bar"] [data-testid="global-cart-continue"] { min-width: 0 !important; padding: 12px 18px !important; font-size: 14px !important; min-height: 44px !important; }
        }
      `}</style>
      <div style={{ display: "flex", alignItems: "center", gap: 18, fontSize: 14 }}>
        <div>
          <div style={{ fontSize: 12, color: "#5e6473" }}>Ingressos selecionados</div>
          <div data-testid="global-cart-qty" style={{ fontWeight: 700, color: "#1a1a1a" }}>
            {totalQty}
          </div>
        </div>
        <div>
          <div style={{ fontSize: 12, color: "#5e6473" }}>Total</div>
          <div data-testid="global-cart-total" style={{ fontWeight: 700, color: "#1a1a1a" }}>
            {BRL(totalValue)}
          </div>
        </div>
      </div>
      <button
        onClick={handleContinue}
        disabled={!canContinue}
        data-testid="global-cart-continue"
        style={{
          minWidth: 180,
          padding: "14px 28px",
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
  );
}
