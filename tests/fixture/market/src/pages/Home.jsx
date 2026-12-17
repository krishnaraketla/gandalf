import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Art, Price, ProductCard, Stars } from "../components.jsx";
import { DEPARTMENTS, PRODUCTS, byId } from "../data.js";
import { useStore } from "../store.jsx";

const SLIDES = [
  { title: "The Long Road Sale", text: "Up to 30% off packs, tents and boots before the season turns.", to: "/search?department=sports", tone: "moss" },
  { title: "Second Breakfast, sorted", text: "Kettles, pans and pantry jars. Use code SECONDBREAKFAST for 15% off Home & Kitchen.", to: "/search?department=home", tone: "ember" },
  { title: "New in Books", text: "Illustrated editions, folded maps and the Red Book itself.", to: "/search?department=books", tone: "dusk" },
];

export default function Home() {
  const { state } = useStore();
  const [slide, setSlide] = useState(0);
  const [picked, setPicked] = useState(null);  // recommendations arrive late, from the server
  useEffect(() => {
    const turn = setInterval(() => setSlide(s => (s + 1) % SLIDES.length), 6000);
    return () => clearInterval(turn);
  }, []);
  useEffect(() => {
    let live = true;
    fetch("/api/recommendations").then(r => r.json()).then(said => live && setPicked(said.ids.map(byId))).catch(() => live && setPicked([]));
    return () => { live = false; };
  }, []);
  const deals = PRODUCTS.filter(p => p.listPrice).sort((a, b) => b.listPrice - b.price - (a.listPrice - a.price)).slice(0, 8);
  const now = SLIDES[slide];

  return (
    <div className="home">
      <section className={`hero ${now.tone}`} aria-roledescription="carousel" aria-label="Featured">
        <div className="hero-text">
          <h1>{now.title}</h1>
          <p>{now.text}</p>
          <Link to={now.to} className="button primary">Shop now</Link>
        </div>
        <div className="hero-dots">
          {SLIDES.map((s, at) => <button key={s.title} type="button" aria-label={`Show ${s.title}`} aria-current={at === slide ? "true" : undefined} onClick={() => setSlide(at)} />)}
        </div>
      </section>

      <section aria-labelledby="shop-by">
        <h2 id="shop-by">Shop by department</h2>
        <div className="tiles">
          {DEPARTMENTS.map(d => (
            <Link key={d.id} to={`/search?department=${d.id}`} className="tile">
              <span className="tile-icon" aria-hidden="true">{d.icon}</span>
              <b>{d.name}</b>
              <small>{d.blurb}</small>
            </Link>
          ))}
        </div>
      </section>

      <section aria-labelledby="deals">
        <div className="row-head"><h2 id="deals">Today's deals</h2><Link to="/search?deals=1">See all deals</Link></div>
        <div className="strip">{deals.map(p => <ProductCard key={p.id} product={p} />)}</div>
      </section>

      <section aria-labelledby="for-you">
        <h2 id="for-you">Recommended for you</h2>
        {picked === null ? <p className="loading" role="status"><span className="spinner" /> Loading recommendations…</p> : (
          <div className="strip">{picked.map(p => <ProductCard key={p.id} product={p} />)}</div>
        )}
      </section>

      {state.recent.length > 0 && (
        <section aria-labelledby="recent">
          <h2 id="recent">Your browsing history</h2>
          <div className="mini-row">
            {state.recent.map(byId).filter(Boolean).map(p => (
              <Link key={p.id} to={`/product/${p.id}`} className="mini">
                <Art product={p} size="mini" />
                <span>{p.title}</span>
                <Stars rating={p.rating} small />
                <Price product={p} />
              </Link>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
