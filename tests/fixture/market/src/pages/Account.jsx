import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { money } from "../data.js";
import { useStore } from "../store.jsx";

export default function Account() {
  const { state, dispatch, toast } = useStore();
  const navigate = useNavigate();
  const { hash } = useLocation();
  const [tab, setTab] = useState(hash === "#orders" ? "orders" : hash === "#listings" ? "listings" : "overview");
  useEffect(() => { if (hash === "#orders") setTab("orders"); }, [hash]);

  if (!state.user) {
    return (
      <div className="empty">
        <h1>Your account</h1>
        <p>Sign in to see your orders, listings and settings.</p>
        <Link className="button primary" to="/signin?next=/account">Sign in</Link>
      </div>
    );
  }
  const signOut = () => {
    if (window.confirm("Sign out of Mirkwood Market?")) {
      dispatch({ type: "signout" });
      toast("You're signed out");
      navigate("/");
    }
  };

  return (
    <div className="account-page">
      <h1>Hello, {state.user.name}</h1>
      <div role="tablist" aria-label="Account">
        {[["overview", "Overview"], ["orders", `Orders (${state.orders.length})`], ["listings", `Your listings (${state.listings.length})`]].map(([key, name]) => (
          <button key={key} type="button" role="tab" aria-selected={tab === key} onClick={() => setTab(key)}>{name}</button>
        ))}
      </div>
      <div role="tabpanel" className="tab-panel">
        {tab === "overview" && (
          <div className="tiles">
            <button type="button" className="tile" onClick={() => setTab("orders")}><span className="tile-icon">📦</span><b>Your orders</b><small>Track, download invoices</small></button>
            <Link to="/wishlist" className="tile"><span className="tile-icon">♥</span><b>Your wishlist</b><small>{state.wishlist.length} saved</small></Link>
            <Link to="/sell" className="tile"><span className="tile-icon">🏷️</span><b>Sell an item</b><small>List something in minutes</small></Link>
            <div className="tile"><span className="tile-icon">✉️</span><b>Signed in as</b><small>{state.user.email}</small></div>
          </div>
        )}
        {tab === "orders" && (state.orders.length === 0 ? <p className="muted">No orders yet. <Link to="/">Start shopping</Link></p> : (
          <ul className="orders">
            {state.orders.map(order => (
              <li key={order.id} className="box order-row">
                <div><b>{order.id}</b><p className="muted small">Placed {order.placed} · {order.items.length} item{order.items.length === 1 ? "" : "s"} · {money(order.total)}</p></div>
                <div className="order-actions">
                  <Link to={`/order/${order.id}`}>View order</Link>
                  <a href={`/api/orders/${order.id}/invoice.csv`} download>Download invoice</a>
                </div>
              </li>
            ))}
          </ul>
        ))}
        {tab === "listings" && (state.listings.length === 0 ? <p className="muted">You haven't listed anything. <Link to="/sell">Sell an item</Link></p> : (
          <ul className="orders">
            {state.listings.map(l => <li key={l.id} className="box order-row"><div><b>{l.title}</b><p className="muted small">{l.id} · {money(l.price)} · {l.condition}</p></div></li>)}
          </ul>
        ))}
      </div>
      <button type="button" className="button" onClick={signOut}>Sign out</button>
    </div>
  );
}
