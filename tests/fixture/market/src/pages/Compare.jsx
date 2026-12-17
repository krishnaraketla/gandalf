import { Link, useSearchParams } from "react-router-dom";
import { Art, Stars } from "../components.jsx";
import { byId, money, sellerOf } from "../data.js";
import { useStore } from "../store.jsx";

export default function Compare() {
  const [params, setParams] = useSearchParams();
  const { dispatch, toast } = useStore();
  const ids = (params.get("ids") || "").split(",").filter(Boolean);
  const items = ids.map(byId).filter(Boolean);
  if (items.length === 0) return <div className="empty"><h1>Compare items</h1><p>Right-click any product and choose “Compare” to add it here.</p><Link to="/">Browse the shop</Link></div>;
  const drop = id => setParams({ ids: ids.filter(i => i !== String(id)).join(",") });
  const rows = [
    ["Price", p => money(p.price)], ["Rating", p => <Stars rating={p.rating} count={p.reviews} small />], ["Brand", p => p.brand],
    ["Seller", p => sellerOf(p).name], ["In stock", p => (p.stock ? "Yes" : "No")], ["Fast delivery", p => (p.prime ? "Yes" : "No")],
    ...items[0].specs.slice(1, 3).map(([name]) => [name, p => p.specs.find(s => s[0] === name)?.[1] || "—"]),
  ];

  return (
    <div className="compare-page">
      <h1>Compare {items.length} item{items.length === 1 ? "" : "s"}</h1>
      <div className="table-scroll">
        <table className="compare">
          <thead><tr><td />{items.map(p => (
            <th key={p.id} scope="col"><Art product={p} size="mini" /><Link to={`/product/${p.id}`}>{p.title}</Link>
              <button type="button" className="link-button small" onClick={() => drop(p.id)}>Remove</button></th>
          ))}</tr></thead>
          <tbody>
            {rows.map(([name, show]) => <tr key={name}><th scope="row">{name}</th>{items.map(p => <td key={p.id}>{show(p)}</td>)}</tr>)}
            <tr><td />{items.map(p => (
              <td key={p.id}>{p.sizes.length ? <Link to={`/product/${p.id}`}>Choose a size</Link> : (
                <button type="button" className="button small" disabled={!p.stock} onClick={() => { dispatch({ type: "add", id: p.id, option: p.colors[0] || p.formats[0] || "", quantity: 1 }); toast(`Added ${p.title} to your cart`); }}>Add to cart</button>
              )}</td>
            ))}</tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}
