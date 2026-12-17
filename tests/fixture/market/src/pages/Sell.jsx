import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { DEPARTMENTS } from "../data.js";
import { useStore } from "../store.jsx";

const BLANK = { title: "", category: "", condition: "New", price: "", quantity: "1", description: "", freeShipping: false };

export default function Sell() {
  const { dispatch, toast } = useStore();
  const [draft, setDraft] = useState(BLANK), [photos, setPhotos] = useState([]);
  const [problems, setProblems] = useState([]), [listed, setListed] = useState(null), [busy, setBusy] = useState(false);
  useEffect(() => () => photos.forEach(p => URL.revokeObjectURL(p.url)), [photos]);

  const set = key => event => setDraft(d => ({ ...d, [key]: event.target.type === "checkbox" ? event.target.checked : event.target.value }));
  const picked = event => setPhotos([...event.target.files].slice(0, 6).map(file => ({ name: file.name, size: file.size, url: URL.createObjectURL(file) })));
  const list = async event => {
    event.preventDefault();
    const found = [];
    if (draft.title.trim().length < 4) found.push("Give the item a title of at least 4 letters.");
    if (!draft.category) found.push("Choose a category.");
    if (!(Number(draft.price) > 0)) found.push("Set a price above $0.");
    if (draft.description.trim().length < 10) found.push("Describe the item in a sentence or two.");
    if (photos.length === 0) found.push("Add at least one photo.");
    setProblems(found);
    if (found.length) return;
    setBusy(true);
    const listing = { ...draft, title: draft.title.trim(), description: draft.description.trim(), price: Number(draft.price), quantity: Number(draft.quantity), photos: photos.map(p => p.name) };
    try {
      const reply = await fetch("/api/listings", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(listing) });
      const said = await reply.json();
      if (!reply.ok) throw new Error(said.error);
      dispatch({ type: "listed", listing: { ...listing, id: said.id } });
      setListed({ ...listing, id: said.id });
      toast("Your item is listed");
    } catch (error) {
      setProblems([error.message || "The listing didn't go through."]);
    }
    setBusy(false);
  };

  if (listed) {
    return (
      <div className="box narrow center">
        <h1>Your item is live</h1>
        <p><b>{listed.title}</b> is listed as <b data-testid="listing-id">{listed.id}</b>.</p>
        <div className="order-actions">
          <button type="button" className="button" onClick={() => { setListed(null); setDraft(BLANK); setPhotos([]); }}>List another item</button>
          <Link className="button primary" to="/account#listings">See your listings</Link>
        </div>
      </div>
    );
  }

  return (
    <form className="sell-page box" onSubmit={list} noValidate>
      <h1>Sell an item</h1>
      {problems.length > 0 && <div className="problems" role="alert"><ul>{problems.map(p => <li key={p}>{p}</li>)}</ul></div>}
      <label className="field">Item title <input value={draft.title} onChange={set("title")} placeholder="e.g. Hand-carved walking staff" maxLength={80} /></label>
      <div className="form-grid">
        <label className="field">Category
          <select value={draft.category} onChange={set("category")}>
            <option value="">Choose a category</option>
            {DEPARTMENTS.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
        </label>
        <label className="field">Price (USD) <input type="number" min="0" step="0.01" value={draft.price} onChange={set("price")} /></label>
        <label className="field">Quantity <input type="number" min="1" max="99" value={draft.quantity} onChange={set("quantity")} /></label>
      </div>
      <fieldset className="plain options">
        <legend>Condition</legend>
        {["New", "Like new", "Used", "For parts"].map(c => <label key={c} className="check"><input type="radio" name="condition" checked={draft.condition === c} onChange={() => setDraft(d => ({ ...d, condition: c }))} /> {c}</label>)}
      </fieldset>
      <label className="field">Description <textarea rows="5" value={draft.description} onChange={set("description")} placeholder="What it is, how it's been used, anything a buyer should know." /></label>
      <label className="field">Photos <input type="file" accept="image/*" multiple onChange={picked} /></label>
      {photos.length > 0 && (
        <ul className="photos" aria-label="Chosen photos">
          {photos.map(p => <li key={p.url}><img src={p.url} alt={p.name} /><span className="small">{p.name}</span></li>)}
        </ul>
      )}
      <label className="check"><input type="checkbox" checked={draft.freeShipping} onChange={set("freeShipping")} /> Offer free shipping</label>
      <button type="submit" className="button primary" disabled={busy}>{busy ? "Listing…" : "List item"}</button>
    </form>
  );
}
