import { Link } from "react-router-dom";
import { Art, Price, Stars } from "../components.jsx";
import { byId } from "../data.js";
import { useStore } from "../store.jsx";

export default function Wishlist() {
  const { state, dispatch, toast } = useStore();
  const wished = state.wishlist.map(byId).filter(Boolean);
  const share = async () => {
    const link = `${window.location.origin}/wishlist`;
    try { await navigator.clipboard.writeText(link); toast("Wishlist link copied"); } catch { window.prompt("Copy this link to share your wishlist:", link); }
  };

  return (
    <div className="wishlist-page">
      <div className="row-head"><h1>Your wishlist</h1>{wished.length > 0 && <button type="button" className="button" onClick={share}>Share wishlist</button>}</div>
      {wished.length === 0 ? <div className="empty"><p>Nothing saved yet. Tap ♡ on anything you like.</p><Link to="/" className="button primary">Browse the shop</Link></div> : (
        <ul className="lines">
          {wished.map(p => (
            <li key={p.id} className="line">
              <Link to={`/product/${p.id}`}><Art product={p} size="mini" /></Link>
              <div className="line-info">
                <Link to={`/product/${p.id}`} className="line-title">{p.title}</Link>
                <Stars rating={p.rating} count={p.reviews} small />
                <div className="line-actions">
                  {p.sizes.length ? <Link to={`/product/${p.id}`}>Choose a size</Link> : (
                    <button type="button" className="link-button" disabled={p.stock === 0}
                      onClick={() => { dispatch({ type: "add", id: p.id, option: p.colors[0] || p.formats[0] || "", quantity: 1 }); dispatch({ type: "wish", id: p.id }); toast(`Moved ${p.title} to your cart`); }}>
                      Move to cart
                    </button>
                  )}
                  <button type="button" className="link-button" onClick={() => dispatch({ type: "wish", id: p.id })}>Remove</button>
                </div>
              </div>
              <Price product={p} />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
