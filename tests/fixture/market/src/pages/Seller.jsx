import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ProductCard, Stars } from "../components.jsx";
import { PRODUCTS, SELLERS } from "../data.js";
import { useStore } from "../store.jsx";

export default function Seller() {
  const { id } = useParams();
  const { toast } = useStore();
  const seller = SELLERS.find(s => s.id === id);
  const [following, setFollowing] = useState(false), [message, setMessage] = useState("");
  if (!seller) return <div className="empty"><h1>No such shop</h1><Link to="/">Back to the market</Link></div>;
  const goods = PRODUCTS.filter(p => p.seller === seller.id);

  return (
    <div className="seller-page">
      <section className="seller-head box">
        <div className="seller-badge" aria-hidden="true">{seller.name[0]}</div>
        <div>
          <h1>{seller.name}</h1>
          <p className="muted">{seller.place} · Selling since {seller.since}</p>
          <Stars rating={seller.rating} small /> <span className="small">{seller.rating} seller rating</span>
          <p>{seller.about}</p>
        </div>
        <button type="button" className="button" aria-pressed={following} onClick={() => { setFollowing(f => !f); toast(following ? `Unfollowed ${seller.name}` : `Following ${seller.name}`); }}>
          {following ? "Following" : "Follow shop"}
        </button>
      </section>
      <section aria-labelledby="goods"><h2 id="goods">{goods.length} items from {seller.name}</h2><div className="grid">{goods.map(p => <ProductCard key={p.id} product={p} />)}</div></section>
      <form className="box contact" onSubmit={event => { event.preventDefault(); if (message.trim()) { toast("Message sent to the seller"); setMessage(""); } }}>
        <h2>Contact the seller</h2>
        <label className="field">Your message <textarea rows="3" value={message} onChange={event => setMessage(event.target.value)} /></label>
        <button type="submit" className="button">Send message</button>
      </form>
    </div>
  );
}
