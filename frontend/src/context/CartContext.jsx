import { createContext, useCallback, useContext, useEffect, useState } from "react";

/**
 * Shared, cross-page shopping cart.
 *
 * A buyer can pick tickets on /camarote/allegria, then go back to the Home
 * page and pick more tickets on /camarote/lounge-carioca — both sets of
 * tickets must end up in the SAME cart/checkout instead of one overwriting
 * the other. Items are partitioned by `venueSlug`: writing a camarote's
 * selection only replaces that camarote's own items, every other camarote's
 * items are left untouched.
 *
 * Persisted to localStorage under "dr_cart" (same key the static checkout
 * funnel pages — checkout.html, dados.html, pix.html, etc. — already read).
 */
const CartContext = createContext(null);
const STORAGE_KEY = "dr_cart";

function loadItems() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed.items) ? parsed.items : [];
  } catch (_) {
    return [];
  }
}

function persistItems(items) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ items, savedAt: Date.now() }));
  } catch (_) {}
}

export function CartProvider({ children }) {
  const [items, setItems] = useState(loadItems);

  useEffect(() => {
    persistItems(items);
  }, [items]);

  // Keep multiple tabs/windows in sync.
  useEffect(() => {
    const onStorage = (e) => {
      if (e.key === STORAGE_KEY) setItems(loadItems());
    };
    window.addEventListener("storage", onStorage);
    return () => window.removeEventListener("storage", onStorage);
  }, []);

  const getVenueItems = useCallback(
    (venueSlug) => items.filter((it) => it.venueSlug === venueSlug),
    [items]
  );

  // Replaces only this venue's items; every other camarote's items stay put.
  const setVenueItems = useCallback((venueSlug, venueItems) => {
    setItems((prev) => [...prev.filter((it) => it.venueSlug !== venueSlug), ...venueItems]);
  }, []);

  const clearCart = useCallback(() => setItems([]), []);

  const totalQty = items.reduce((s, i) => s + (i.qty || 0), 0);
  const totalValue = items.reduce((s, i) => s + (i.unit || 0) * (i.qty || 0), 0);

  return (
    <CartContext.Provider
      value={{ items, getVenueItems, setVenueItems, clearCart, totalQty, totalValue }}
    >
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error("useCart must be used within a CartProvider");
  return ctx;
}
