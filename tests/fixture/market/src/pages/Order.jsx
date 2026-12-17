import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Art } from "../components.jsx";
import { byId, money } from "../data.js";
import { useStore } from "../store.jsx";

export default function Order() {
  const { id } = useParams();
  const { state } = useStore();
  const [order, setOrder] = useState(() => state.orders.find(o => o.id === id) || null);
  const [missing, setMissing] = useState(false);

  useEffect(() => {
    if (order) return;
    fetch(`/api/orders/${encodeURIComponent(id)}`).then(r => (r.ok ? r.json() : Promise.reject())).then(setOrder).catch(() => setMissing(true));
  }, [id]);

  if (missing) return <div className="empty"><h1>We couldn't find order {id}</h1><Link to="/account#orders">Your orders</Link></div>;
  if (!order) return <p className="loading" role="status"><span className="spinner" /> Loading your order…</p>;
  const ship = order.shipping;

  return (
    <div className="order-page">
      <div className="placed-banner" role="status">
        <span className="tick" aria-hidden="true">✓</span>
        <div>
          <h1>Thank you, your order is placed</h1>
          <p>Order number <b data-testid="order-id">{order.id}</b>. A receipt is on its way to {ship.email}.</p>
        </div>
      </div>
      <div className="order-layout">
        <section aria-labelledby="items-heading" className="box">
          <h2 id="items-heading">Items</h2>
          <ul className="review-lines">
            {order.items.map(item => (
              <li key={`${item.id}-${item.option}`}>
                {byId(item.id) && <Art product={byId(item.id)} size="tiny" />}
                <span>{item.title}{item.option && <span className="muted"> ({item.option})</span>} × {item.quantity}</span>
                <b>{money(item.price * item.quantity)}</b>
              </li>
            ))}
          </ul>
          <table className="sums"><tbody>
            <tr><th scope="row">Shipping ({order.delivery})</th><td>{order.shippingCost ? money(order.shippingCost) : "FREE"}</td></tr>
            {order.discount > 0 && <tr><th scope="row">Coupon</th><td>−{money(order.discount)}</td></tr>}
            {order.giftWrap && <tr><th scope="row">Gift wrap</th><td>{money(3.99)}</td></tr>}
            <tr><th scope="row">Tax</th><td>{money(order.tax)}</td></tr>
            <tr className="grand"><th scope="row">Total charged</th><td>{money(order.total)}</td></tr>
          </tbody></table>
        </section>
        <aside className="box">
          <h2>Shipping to</h2>
          <address>{ship.name}<br />{ship.address}{ship.address2 && <>, {ship.address2}</>}<br />{ship.city}{ship.state && `, ${ship.state}`} {ship.zip}<br />{ship.country}</address>
          <h2>Paid with</h2>
          <p>{order.payment.brand} ending in {order.payment.last4}</p>
          {order.giftMessage && <><h2>Gift message</h2><p>“{order.giftMessage}”</p></>}
          <div className="order-actions">
            <a className="button" href={`/api/orders/${order.id}/invoice.csv`} download>Download invoice</a>
            <button type="button" className="button" onClick={() => window.print()}>Print receipt</button>
            <Link className="button primary" to="/">Continue shopping</Link>
          </div>
        </aside>
      </div>
    </div>
  );
}
