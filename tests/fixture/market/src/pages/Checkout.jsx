import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Art } from "../components.jsx";
import { COUNTRIES, SHIPPING, STATES, money } from "../data.js";
import { totals, useStore } from "../store.jsx";

const WRAP = 3.99;
const BLANK = { name: "", address: "", address2: "", city: "", country: "United States", state: "", zip: "", phone: "", email: "" };
const HOME = { name: "Frodo Baggins", address: "1 Bagshot Row", address2: "Bag End", city: "Hobbiton", country: "United States", state: "Washington", zip: "98101", phone: "555-0111", email: "shopper@example.com" };

export default function Checkout() {
  const { state, dispatch, toast } = useStore();
  const navigate = useNavigate();
  const [where, setWhere] = useState(() => ({ ...BLANK, email: state.user?.email || "" }));
  const [delivery, setDelivery] = useState("standard"), [wrap, setWrap] = useState(false), [terms, setTerms] = useState(false);
  const [card, setCard] = useState(null), [frame, setFrame] = useState(0);
  const [problems, setProblems] = useState([]), [placing, setPlacing] = useState(false);
  const sum = totals(state, delivery);
  const total = Math.round((sum.total + (wrap ? WRAP : 0)) * 100) / 100;
  const regions = STATES[where.country];

  useEffect(() => {
    const heard = event => {
      if (event.origin === window.location.origin && event.data?.type === "ent-pay") {
        setCard({ token: event.data.token, brand: event.data.brand, last4: event.data.last4 });
        toast(`${event.data.brand} ending ${event.data.last4} added`);
      }
    };
    window.addEventListener("message", heard);
    return () => window.removeEventListener("message", heard);
  }, [toast]);

  if (sum.lines.length === 0) {
    return <div className="empty"><h1>Your cart is empty</h1><p>Add something before checking out.</p><Link to="/" className="button primary">Continue shopping</Link></div>;
  }

  const set = key => event => setWhere(w => ({ ...w, [key]: event.target.value, ...(key === "country" && { state: "" }) }));
  const missing = () => {
    const found = [];
    if (!where.name.trim()) found.push("Enter the full name for delivery.");
    if (!where.address.trim()) found.push("Enter a street address.");
    if (!where.city.trim()) found.push("Enter a city.");
    if (regions && !where.state) found.push("Choose a state or province.");
    if (!/^[A-Za-z0-9 -]{3,10}$/.test(where.zip.trim())) found.push("Enter a valid ZIP or postal code.");
    if (!/^[0-9 ()+-]{7,}$/.test(where.phone.trim())) found.push("Enter a phone number so the courier can reach you.");
    if (!/^\S+@\S+\.\S+$/.test(where.email.trim())) found.push("Enter an email for your receipt.");
    if (!card) found.push("Add a card in the payment section.");
    if (!terms) found.push("Agree to the terms of sale.");
    return found;
  };
  const place = async event => {
    event.preventDefault();
    const found = missing();
    setProblems(found);
    if (found.length) return window.scrollTo(0, 0);
    if (!window.confirm(`Place order for ${money(total)}?`)) return;
    setPlacing(true);
    const order = {
      items: sum.lines.map(l => ({ id: l.id, title: l.product.title, option: l.option, quantity: l.quantity, price: l.product.price })),
      shipping: Object.fromEntries(Object.entries(where).map(([k, v]) => [k, v.trim()])), delivery: sum.way.name, shippingCost: sum.shipping,
      payment: card, coupon: state.coupon, discount: sum.discount, giftWrap: wrap, giftMessage: state.note, tax: sum.tax, total,
    };
    try {
      const reply = await fetch("/api/orders", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(order) });
      const said = await reply.json();
      if (!reply.ok) throw new Error(said.error || "The order didn't go through.");
      dispatch({ type: "placed", order: { ...order, id: said.id, placed: new Date().toISOString().slice(0, 16).replace("T", " ") } });
      navigate(`/order/${said.id}`);
    } catch (error) {
      setProblems([error.message]);
      setPlacing(false);
    }
  };

  return (
    <form className="checkout-page" onSubmit={place} noValidate>
      <div className="checkout-main">
        <h1>Checkout</h1>
        {problems.length > 0 && (
          <div className="problems" role="alert">
            <b>Please fix the following:</b>
            <ul>{problems.map(p => <li key={p}>{p}</li>)}</ul>
          </div>
        )}

        <section className="step" aria-labelledby="ship-heading">
          <h2 id="ship-heading"><span className="step-number">1</span> Shipping address</h2>
          {state.user && <button type="button" className="link-button" onClick={() => setWhere(HOME)}>Use my saved address (Bag End)</button>}
          <div className="form-grid">
            <label className="field span">Full name <input autoComplete="name" value={where.name} onChange={set("name")} /></label>
            <label className="field span">Street address <input autoComplete="address-line1" value={where.address} onChange={set("address")} placeholder="Street and number" /></label>
            <label className="field span">Apartment, suite, etc. (optional) <input autoComplete="address-line2" value={where.address2} onChange={set("address2")} /></label>
            <label className="field">City <input autoComplete="address-level2" value={where.city} onChange={set("city")} /></label>
            <label className="field">Country
              <select autoComplete="country-name" value={where.country} onChange={set("country")}>{COUNTRIES.map(c => <option key={c}>{c}</option>)}</select>
            </label>
            {regions ? (
              <label className="field">{where.country === "Canada" ? "Province" : "State"}
                <select value={where.state} onChange={set("state")}>
                  <option value="">Choose…</option>
                  {regions.map(r => <option key={r}>{r}</option>)}
                </select>
              </label>
            ) : (
              <label className="field">Region (optional) <input value={where.state} onChange={set("state")} /></label>
            )}
            <label className="field">ZIP / Postal code <input autoComplete="postal-code" value={where.zip} onChange={set("zip")} /></label>
            <label className="field">Phone number <input type="tel" autoComplete="tel" value={where.phone} onChange={set("phone")} /></label>
            <label className="field">Email for your receipt <input type="email" autoComplete="email" value={where.email} onChange={set("email")} /></label>
          </div>
        </section>

        <section className="step" aria-labelledby="delivery-heading">
          <h2 id="delivery-heading"><span className="step-number">2</span> Delivery</h2>
          <fieldset className="plain delivery">
            <legend className="sr">Delivery speed</legend>
            {SHIPPING.map(way => {
              const free = way.freeOver && sum.subtotal - sum.discount >= way.freeOver;
              return (
                <label key={way.id} className={`choice${delivery === way.id ? " on" : ""}`}>
                  <input type="radio" name="delivery" value={way.id} checked={delivery === way.id} onChange={() => setDelivery(way.id)} />
                  <span><b>{way.name}</b> · {way.days}</span>
                  <span className="choice-price">{free ? "FREE" : money(way.price)}</span>
                </label>
              );
            })}
          </fieldset>
        </section>

        <section className="step" aria-labelledby="pay-heading">
          <h2 id="pay-heading"><span className="step-number">3</span> Payment</h2>
          {card ? (
            <p className="card-on" data-testid="card-on">💳 {card.brand} ending in {card.last4} <button type="button" className="link-button" onClick={() => { setCard(null); setFrame(f => f + 1); }}>Change card</button></p>
          ) : (
            <iframe key={frame} src="/pay.html" title="Secure card entry" className="pay-frame" />
          )}
          <p className="muted small">Test card: 4242 4242 4242 4242, any future expiry, any 3-digit CVC.</p>
        </section>

        <section className="step" aria-labelledby="extras-heading">
          <h2 id="extras-heading"><span className="step-number">4</span> Review</h2>
          <label className="check"><input type="checkbox" checked={wrap} onChange={event => setWrap(event.target.checked)} /> Gift wrap the order (+{money(WRAP)})</label>
          {state.note && <p className="small">Gift message: “{state.note}”</p>}
          <ul className="review-lines">
            {sum.lines.map(l => (
              <li key={l.key}><Art product={l.product} size="tiny" /> <span>{l.product.title}{l.option && <span className="muted"> ({l.option})</span>} × {l.quantity}</span> <b>{money(l.product.price * l.quantity)}</b></li>
            ))}
          </ul>
          <label className="check"><input type="checkbox" checked={terms} onChange={event => setTerms(event.target.checked)} /> I agree to the <Link to="/help#terms" target="_blank">terms of sale</Link></label>
        </section>
      </div>

      <aside className="checkout-side" aria-label="Order total">
        <div className="box sticky">
          <button type="submit" className="button buy wide" disabled={placing}>{placing ? "Placing your order…" : "Place your order"}</button>
          <table className="sums"><tbody>
            <tr><th scope="row">Items ({sum.count})</th><td>{money(sum.subtotal)}</td></tr>
            {sum.discount > 0 && <tr><th scope="row">Coupon ({state.coupon})</th><td>−{money(sum.discount)}</td></tr>}
            <tr><th scope="row">Shipping ({sum.way.name})</th><td>{sum.shipping ? money(sum.shipping) : "FREE"}</td></tr>
            {wrap && <tr><th scope="row">Gift wrap</th><td>{money(WRAP)}</td></tr>}
            <tr><th scope="row">Tax</th><td>{money(sum.tax)}</td></tr>
            <tr className="grand"><th scope="row">Order total</th><td data-testid="order-total">{money(total)}</td></tr>
          </tbody></table>
        </div>
      </aside>
    </form>
  );
}
