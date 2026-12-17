import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Art, ProductCard } from "../components.jsx";
import { COUPONS, PRODUCTS, byId, money } from "../data.js";
import { totals, useStore } from "../store.jsx";

export default function Cart() {
  const { state, dispatch, toast } = useStore();
  const navigate = useNavigate();
  const [code, setCode] = useState(""), [over, setOver] = useState(""), [dragging, setDragging] = useState("");
  const sum = totals(state);
  const saved = state.saved.map(line => ({ ...line, product: byId(line.id) })).filter(line => line.product);

  const remove = line => {
    if (window.confirm(`Remove ${line.product.title} from your cart?`)) {
      dispatch({ type: "remove", key: line.key });
      toast(`Removed ${line.product.title}`);
    }
  };
  const apply = event => {
    event.preventDefault();
    const wanted = code.trim().toUpperCase();
    if (!COUPONS[wanted]) return toast(`“${code.trim()}” isn't a coupon we know`, "bad");
    dispatch({ type: "coupon", code: wanted });
    setCode("");
    toast(`Coupon applied: ${COUPONS[wanted].label}`);
  };
  const note = () => {
    const said = window.prompt("Write a gift message (it is printed on the packing slip):", state.note);
    if (said !== null) dispatch({ type: "note", note: said.trim().slice(0, 200) });
  };
  const drop = (where, event) => {
    event.preventDefault();
    const key = event.dataTransfer.getData("text/plain") || dragging;
    setOver(""); setDragging("");
    if (where === "saved" && state.cart.some(l => l.key === key)) { dispatch({ type: "save", key }); toast("Saved for later"); }
    if (where === "cart" && state.saved.some(l => l.key === key)) { dispatch({ type: "restore", key }); toast("Moved to your cart"); }
  };
  const zone = where => ({
    onDragOver: event => { event.preventDefault(); setOver(where); },
    onDragLeave: () => setOver(""),
    onDrop: event => drop(where, event),
  });
  const grab = key => ({
    draggable: true,
    onDragStart: event => { event.dataTransfer.setData("text/plain", key); event.dataTransfer.effectAllowed = "move"; setDragging(key); },
    onDragEnd: () => { setDragging(""); setOver(""); },
  });

  return (
    <div className="cart-page">
      <section className={`cart-list${over === "cart" ? " drop-here" : ""}`} aria-labelledby="cart-heading" {...zone("cart")}>
        <h1 id="cart-heading">Shopping cart</h1>
        {sum.lines.length === 0 ? (
          <div className="empty">
            <p>Your cart is empty.</p>
            <Link to="/" className="button primary">Continue shopping</Link>
          </div>
        ) : (
          <>
            <p className="muted small">Drag an item to “Saved for later” to keep it for another day.</p>
            <ul className="lines" aria-label="Items in your cart">
              {sum.lines.map(line => (
                <li key={line.key} className={`line${dragging === line.key ? " lifted" : ""}`} data-testid="cart-line" {...grab(line.key)}>
                  <span className="handle" aria-hidden="true" title="Drag to move">⠿</span>
                  <Link to={`/product/${line.id}`}><Art product={line.product} size="mini" /></Link>
                  <div className="line-info">
                    <Link to={`/product/${line.id}`} className="line-title">{line.product.title}</Link>
                    {line.option && <p className="muted small">{line.option}</p>}
                    <p className={line.product.stock === 0 ? "out small" : "in small"}>{line.product.stock === 0 ? "Out of stock" : "In stock"}</p>
                    <div className="line-actions">
                      <label>Qty <select aria-label={`Quantity for ${line.product.title}`} value={line.quantity}
                        onChange={event => dispatch({ type: "quantity", key: line.key, quantity: Number(event.target.value) })}>
                        {Array.from({ length: 10 }, (_, at) => <option key={at + 1} value={at + 1}>{at + 1}</option>)}
                      </select></label>
                      <button type="button" className="link-button" onClick={() => remove(line)}>Delete</button>
                      <button type="button" className="link-button" onClick={() => { dispatch({ type: "save", key: line.key }); toast("Saved for later"); }}>Save for later</button>
                    </div>
                  </div>
                  <b className="line-price">{money(line.product.price * line.quantity)}</b>
                </li>
              ))}
            </ul>
            <p className="subtotal-line">Subtotal ({sum.count} item{sum.count === 1 ? "" : "s"}): <b>{money(sum.subtotal)}</b></p>
          </>
        )}
      </section>

      <aside className="cart-side" aria-label="Order summary">
        <div className="box">
          {sum.lines.length > 0 && sum.subtotal - sum.discount < 50 && <p className="small">Add {money(50 - (sum.subtotal - sum.discount))} more for free standard shipping.</p>}
          {sum.lines.length > 0 && sum.subtotal - sum.discount >= 50 && <p className="small in">Your order qualifies for free standard shipping.</p>}
          <p className="big-total">Subtotal: <b data-testid="cart-subtotal">{money(sum.subtotal)}</b></p>
          {sum.coupon && (
            <p className="small">Coupon {state.coupon}: −{money(sum.discount)} <button type="button" className="link-button" onClick={() => dispatch({ type: "coupon", code: null })}>Remove coupon</button></p>
          )}
          <form className="coupon" onSubmit={apply}>
            <label>Coupon code <input value={code} onChange={event => setCode(event.target.value)} placeholder="e.g. FELLOWSHIP10" /></label>
            <button type="submit">Apply</button>
          </form>
          <p className="small">{state.note ? <>Gift message: “{state.note}”</> : "No gift message."} <button type="button" className="link-button" onClick={note}>{state.note ? "Edit gift message" : "Add a gift message"}</button></p>
          <button type="button" className="button primary wide" disabled={sum.lines.length === 0} onClick={() => navigate("/checkout")}>Proceed to checkout</button>
        </div>
      </aside>

      <section className={`saved${over === "saved" ? " drop-here" : ""}`} aria-labelledby="saved-heading" data-testid="saved-zone" {...zone("saved")}>
        <h2 id="saved-heading">Saved for later ({saved.length})</h2>
        {saved.length === 0 ? <p className="muted drop-hint">Drop items here to save them for later.</p> : (
          <ul className="lines" aria-label="Saved for later">
            {saved.map(line => (
              <li key={line.key} className="line" data-testid="saved-line" {...grab(line.key)}>
                <Art product={line.product} size="mini" />
                <div className="line-info">
                  <Link to={`/product/${line.id}`} className="line-title">{line.product.title}</Link>
                  {line.option && <p className="muted small">{line.option}</p>}
                  <div className="line-actions">
                    <button type="button" className="link-button" onClick={() => dispatch({ type: "restore", key: line.key })}>Move to cart</button>
                    <button type="button" className="link-button" onClick={() => dispatch({ type: "unsave", key: line.key })}>Delete</button>
                  </div>
                </div>
                <b className="line-price">{money(line.product.price)}</b>
              </li>
            ))}
          </ul>
        )}
      </section>

      {sum.lines.length > 0 && (
        <section className="also" aria-labelledby="also">
          <h2 id="also">Frequently bought together</h2>
          <div className="strip">{PRODUCTS.filter(p => !state.cart.some(l => l.id === p.id) && p.rating >= 4.7).slice(0, 5).map(p => <ProductCard key={p.id} product={p} />)}</div>
        </section>
      )}
    </div>
  );
}
