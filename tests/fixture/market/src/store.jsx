// The shopper's state: cart, saved-for-later, wishlist, sign-in, orders and listings. Kept in localStorage,
// so a reload or a new tab finds the same cart. Toasts are passing notices and are not kept.
import { createContext, useCallback, useContext, useEffect, useMemo, useReducer, useState } from "react";
import { COUPONS, SHIPPING, TAX, byId } from "./data.js";

const KEPT = "mirkwood-market";
const EMPTY = { cart: [], saved: [], wishlist: [], user: null, orders: [], listings: [], recent: [], coupon: null, note: "" };

const keyOf = (id, option) => `${id}|${option || ""}`;

function reduce(state, action) {
  switch (action.type) {
    case "add": {
      const key = keyOf(action.id, action.option), there = state.cart.find(line => line.key === key);
      const cart = there
        ? state.cart.map(line => (line.key === key ? { ...line, quantity: Math.min(10, line.quantity + action.quantity) } : line))
        : [...state.cart, { key, id: action.id, option: action.option || "", quantity: Math.min(10, action.quantity) }];
      return { ...state, cart };
    }
    case "quantity":
      return { ...state, cart: state.cart.map(line => (line.key === action.key ? { ...line, quantity: Math.max(1, Math.min(10, action.quantity)) } : line)) };
    case "remove":
      return { ...state, cart: state.cart.filter(line => line.key !== action.key) };
    case "save": {
      const line = state.cart.find(l => l.key === action.key);
      return line ? { ...state, cart: state.cart.filter(l => l.key !== action.key), saved: [...state.saved.filter(l => l.key !== line.key), line] } : state;
    }
    case "restore": {
      const line = state.saved.find(l => l.key === action.key);
      return line ? { ...state, saved: state.saved.filter(l => l.key !== action.key), cart: [...state.cart.filter(l => l.key !== line.key), line] } : state;
    }
    case "unsave":
      return { ...state, saved: state.saved.filter(line => line.key !== action.key) };
    case "wish":
      return { ...state, wishlist: state.wishlist.includes(action.id) ? state.wishlist.filter(id => id !== action.id) : [...state.wishlist, action.id] };
    case "coupon":
      return { ...state, coupon: action.code };
    case "signin":
      return { ...state, user: action.user };
    case "signout":
      return { ...state, user: null };
    case "placed":
      return { ...state, cart: [], coupon: null, note: "", orders: [action.order, ...state.orders] };
    case "note":
      return { ...state, note: action.note };
    case "listed":
      return { ...state, listings: [action.listing, ...state.listings] };
    case "replace":
      return action.state;
    case "viewed":
      return { ...state, recent: [action.id, ...state.recent.filter(id => id !== action.id)].slice(0, 8) };
    default:
      return state;
  }
}

function load() {
  try {
    return { ...EMPTY, ...JSON.parse(localStorage.getItem(KEPT) || "{}") };
  } catch {
    return EMPTY;
  }
}

const Store = createContext(null);

export function StoreProvider({ children }) {
  const [state, dispatch] = useReducer(reduce, undefined, load);
  const [toasts, setToasts] = useState([]);
  useEffect(() => localStorage.setItem(KEPT, JSON.stringify(state)), [state]);
  useEffect(() => {  // another tab changed the cart: this one follows
    const follow = event => event.key === KEPT && dispatch({ type: "replace", state: load() });
    window.addEventListener("storage", follow);
    return () => window.removeEventListener("storage", follow);
  }, []);

  const toast = useCallback((text, kind = "ok") => {
    const id = Math.random().toString(36).slice(2);
    setToasts(all => [...all, { id, text, kind }]);
    setTimeout(() => setToasts(all => all.filter(t => t.id !== id)), 4200);
  }, []);

  const value = useMemo(() => ({ state, dispatch, toast, toasts }), [state, toast, toasts]);
  return <Store.Provider value={value}>{children}</Store.Provider>;
}

export const useStore = () => useContext(Store);

// What the cart comes to: lines with their products, the coupon's saving, shipping, tax and total.
export function totals(state, shippingId = "standard") {
  const lines = state.cart.map(line => ({ ...line, product: byId(line.id) })).filter(line => line.product);
  const subtotal = lines.reduce((sum, line) => sum + line.product.price * line.quantity, 0);
  const coupon = state.coupon && COUPONS[state.coupon];
  const eligible = coupon?.department ? lines.filter(l => l.product.department === coupon.department).reduce((s, l) => s + l.product.price * l.quantity, 0) : subtotal;
  const discount = coupon ? Math.round(eligible * coupon.off * 100) / 100 : 0;
  const way = SHIPPING.find(s => s.id === shippingId) || SHIPPING[0];
  const shipping = lines.length === 0 ? 0 : way.freeOver && subtotal - discount >= way.freeOver ? 0 : way.price;
  const tax = Math.round((subtotal - discount) * TAX * 100) / 100;
  const total = Math.round((subtotal - discount + shipping + tax) * 100) / 100;
  const count = lines.reduce((sum, line) => sum + line.quantity, 0);
  return { lines, subtotal, discount, coupon, shipping, way, tax, total, count };
}
