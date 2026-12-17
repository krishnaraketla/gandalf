import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Art, Crumbs, Price, ProductCard, Stars } from "../components.jsx";
import { PRODUCTS, byId, departmentOf, money, reviewsOf, sellerOf } from "../data.js";
import { useStore } from "../store.jsx";

export default function Product() {
  const { id } = useParams();
  const product = byId(id);
  const navigate = useNavigate();
  const { state, dispatch, toast } = useStore();
  const [colour, setColour] = useState(""), [size, setSize] = useState(""), [format, setFormat] = useState("");
  const [quantity, setQuantity] = useState(1), [gift, setGift] = useState(false), [zoom, setZoom] = useState(false);
  const [tab, setTab] = useState("description"), [problem, setProblem] = useState("");
  const [zip, setZip] = useState(""), [arrives, setArrives] = useState("");
  const [reviews, setReviews] = useState([]), [questions, setQuestions] = useState([]);
  const [draft, setDraft] = useState({ stars: 0, title: "", text: "" }), [helpful, setHelpful] = useState({});

  useEffect(() => {
    if (!product) return;
    setColour(product.colors[0] || ""); setSize(""); setFormat(product.formats[0] || ""); setQuantity(1); setGift(false);
    setZoom(false); setTab("description"); setProblem(""); setArrives(""); setReviews(reviewsOf(product)); setQuestions([]);
    dispatch({ type: "viewed", id: product.id });
    window.scrollTo(0, 0);
  }, [id]);

  if (!product) return <div className="empty"><h1>We couldn't find that item</h1><Link to="/">Back to the shop</Link></div>;

  const seller = sellerOf(product), department = departmentOf(product.department);
  const wished = state.wishlist.includes(product.id);
  const option = [colour, size, format].filter(Boolean).join(", ") + (gift ? " (gift wrapped)" : "");
  const similar = PRODUCTS.filter(p => p.department === product.department && p.id !== product.id).slice(0, 6);

  const ready = () => {
    if (product.stock === 0) return setProblem("This item is out of stock."), false;
    if (product.sizes.length && !size) return setProblem("Choose a size first."), false;
    setProblem("");
    return true;
  };
  const add = () => {
    if (!ready()) return;
    dispatch({ type: "add", id: product.id, option, quantity });
    toast(`Added ${quantity} × ${product.title} to your cart`);
  };
  const buy = () => {
    if (!ready()) return;
    dispatch({ type: "add", id: product.id, option, quantity });
    navigate("/checkout");
  };
  const ask = () => {
    const question = window.prompt("What would you like to ask about this item?");
    if (question && question.trim()) {
      setQuestions(all => [...all, question.trim()]);
      toast("Your question was sent to the seller");
    }
  };
  const report = () => window.alert("Thank you. Our team will look at this listing within a day.");
  const check = event => {
    event.preventDefault();
    setArrives(/^\d{5}$/.test(zip.trim()) ? `Delivers to ${zip.trim()} by ${product.prime ? "Thursday" : "next Monday"}` : "Enter a 5-digit ZIP code.");
  };
  const review = event => {
    event.preventDefault();
    if (!draft.stars || !draft.title.trim() || !draft.text.trim()) return toast("Give a star rating, a title and your review", "bad");
    setReviews(all => [{ id: `mine-${all.length}`, who: state.user?.name || "You", title: draft.title.trim(), text: draft.text.trim(), stars: draft.stars,
      date: new Date().toISOString().slice(0, 10), helpful: 0, verified: false }, ...all]);
    setDraft({ stars: 0, title: "", text: "" });
    toast("Thanks for your review");
  };

  return (
    <div className="product-page">
      <Crumbs trail={[[department.name, `/search?department=${department.id}`], [product.title]]} />
      <div className="product-layout">
        <div className="gallery">
          <div className="main-art" onDoubleClick={() => setZoom(z => !z)} title="Double-click to zoom">
            <Art product={product} size="big" zoom={zoom} />
          </div>
          <p className="muted small">{zoom ? "Zoomed in. Double-click the picture to zoom out." : "Double-click the picture to zoom."}</p>
        </div>

        <div className="buy-info">
          <h1 data-testid="product-title">{product.title}</h1>
          <a className="store-link" href={`/seller/${seller.id}`} target="_blank" rel="noopener">Visit {seller.name} (opens in a new tab)</a>
          <div className="rating-line">
            <Stars rating={product.rating} />
            <a href="#reviews" onClick={() => setTab("reviews")}>{product.reviews.toLocaleString("en-US")} ratings</a>
          </div>
          <hr />
          <Price product={product} big />
          <p className="muted small">Price includes VAT where it applies. Free returns on eligible orders.</p>

          {product.colors.length > 0 && (
            <fieldset className="options">
              <legend>Colour: <b>{colour}</b></legend>
              {product.colors.map(c => (
                <label key={c} className={`swatch${colour === c ? " on" : ""}`}><input type="radio" name="colour" value={c} checked={colour === c} onChange={() => setColour(c)} /> {c}</label>
              ))}
            </fieldset>
          )}
          {product.sizes.length > 0 && (
            <label className="field">Size
              <select aria-label="Size" value={size} onChange={event => setSize(event.target.value)}>
                <option value="">Select a size</option>
                {product.sizes.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
            </label>
          )}
          {product.formats.length > 0 && (
            <label className="field">Format
              <select aria-label="Format" value={format} onChange={event => setFormat(event.target.value)}>
                {product.formats.map(f => <option key={f}>{f}</option>)}
              </select>
            </label>
          )}
          <ul className="bullets">{product.bullets.map(b => <li key={b}>{b}</li>)}</ul>
        </div>

        <aside className="buy-box" aria-label="Buy">
          <Price product={product} big />
          <p className={product.stock === 0 ? "out" : product.stock < 5 ? "low" : "in"} data-testid="stock">
            {product.stock === 0 ? "Out of stock" : product.stock < 5 ? `Only ${product.stock} left in stock, order soon` : "In stock"}
          </p>
          <form className="zip" onSubmit={check}>
            <label>Delivery ZIP code <input inputMode="numeric" value={zip} onChange={event => setZip(event.target.value)} placeholder="e.g. 98101" /></label>
            <button type="submit">Check</button>
          </form>
          {arrives && <p className="arrives" role="status">{arrives}</p>}
          <label className="field">Quantity
            <select aria-label="Quantity" value={quantity} onChange={event => setQuantity(Number(event.target.value))}>
              {Array.from({ length: 10 }, (_, at) => <option key={at + 1} value={at + 1}>{at + 1}</option>)}
            </select>
          </label>
          <label className="check"><input type="checkbox" checked={gift} onChange={event => setGift(event.target.checked)} /> Gift wrap this item</label>
          {problem && <p className="problem" role="alert">{problem}</p>}
          <button type="button" className="button primary wide" onClick={add} disabled={product.stock === 0}>Add to cart</button>
          <button type="button" className="button buy wide" onClick={buy} disabled={product.stock === 0}>Buy now</button>
          <button type="button" className="link-button" aria-pressed={wished} onClick={() => { dispatch({ type: "wish", id: product.id }); toast(wished ? "Removed from your wishlist" : "Saved to your wishlist"); }}>
            {wished ? "♥ In your wishlist" : "♡ Add to wishlist"}
          </button>
          <p className="muted small">Ships from and sold by <Link to={`/seller/${seller.id}`}>{seller.name}</Link>.</p>
          <button type="button" className="link-button small" onClick={report}>Report this listing</button>
        </aside>
      </div>

      <section className="tabs-section">
        <div role="tablist" aria-label="About this item">
          {[["description", "Description"], ["specs", "Specifications"], ["reviews", "Reviews"], ["questions", "Questions"]].map(([key, name]) => (
            <button key={key} type="button" role="tab" aria-selected={tab === key} onClick={() => setTab(key)}>{name}</button>
          ))}
        </div>
        <div role="tabpanel" className="tab-panel">
          {tab === "description" && <p>{product.about}</p>}
          {tab === "specs" && (
            <table className="specs"><tbody>{product.specs.map(([name, value]) => <tr key={name}><th scope="row">{name}</th><td>{value}</td></tr>)}</tbody></table>
          )}
          {tab === "reviews" && <p>Read every review below, or <a href="#write-review">write your own</a>.</p>}
          {tab === "questions" && (
            <div>
              {questions.length === 0 ? <p className="muted">No questions yet.</p> : <ul>{questions.map(q => <li key={q}>Q: {q} <span className="muted">(waiting for the seller)</span></li>)}</ul>}
              <button type="button" className="button" onClick={ask}>Ask a question</button>
            </div>
          )}
        </div>
      </section>

      <section aria-labelledby="similar">
        <h2 id="similar">Customers also viewed</h2>
        <div className="strip">{similar.map(p => <ProductCard key={p.id} product={p} />)}</div>
      </section>

      <section id="reviews" className="reviews" aria-labelledby="reviews-heading">
        <h2 id="reviews-heading">Customer reviews</h2>
        <div className="reviews-layout">
          <div className="review-summary">
            <Stars rating={product.rating} />
            <p><b>{product.rating} out of 5</b></p>
            <p className="muted">{product.reviews.toLocaleString("en-US")} global ratings</p>
            {[5, 4, 3, 2, 1].map(n => {
              const share = Math.max(2, Math.round(100 * Math.exp(-Math.abs(product.rating - n) * 1.6) / 2.1));
              return <div key={n} className="bar-row"><span>{n} star</span><span className="bar"><span style={{ width: `${share}%` }} /></span><span>{share}%</span></div>;
            })}
          </div>
          <div className="review-list">
            {reviews.map(r => (
              <article key={r.id} className="review">
                <p className="who">{r.who}</p>
                <p><Stars rating={r.stars} small /> <b>{r.title}</b></p>
                <p className="muted small">Reviewed on {r.date}{r.verified && " · Verified purchase"}</p>
                <p>{r.text}</p>
                <button type="button" className="small" disabled={helpful[r.id]} onClick={() => setHelpful(h => ({ ...h, [r.id]: true }))}>
                  {helpful[r.id] ? "Thanks for your feedback" : `Helpful (${r.helpful})`}
                </button>
              </article>
            ))}
            <form id="write-review" className="write-review" onSubmit={review}>
              <h3>Write a review</h3>
              <fieldset className="star-pick">
                <legend>Your rating</legend>
                {[1, 2, 3, 4, 5].map(n => (
                  <label key={n}><input type="radio" name="stars" checked={draft.stars === n} onChange={() => setDraft(d => ({ ...d, stars: n }))} /> {`${n} star${n > 1 ? "s" : ""}`}</label>
                ))}
              </fieldset>
              <label className="field">Review title <input value={draft.title} onChange={event => setDraft(d => ({ ...d, title: event.target.value }))} /></label>
              <label className="field">Your review <textarea rows="4" value={draft.text} onChange={event => setDraft(d => ({ ...d, text: event.target.value }))} /></label>
              <button type="submit" className="button">Submit review</button>
            </form>
          </div>
        </div>
      </section>
    </div>
  );
}
