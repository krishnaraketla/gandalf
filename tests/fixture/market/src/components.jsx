// Pieces every page uses: product art, stars, prices, product cards (with their right-click menu),
// the header (search, the Departments menu that opens on hover, account and cart), the footer and toasts.
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, NavLink, useLocation, useNavigate } from "react-router-dom";
import { DEPARTMENTS, money } from "./data.js";
import { totals, useStore } from "./store.jsx";

export function Art({ product, size = "card", zoom = false }) {
  const { hue, icon, title } = product;
  return (
    <svg className={`art art-${size}${zoom ? " zoomed" : ""}`} viewBox="0 0 400 400" role="img" aria-label={title}>
      <defs>
        <linearGradient id={`g${product.id}${size}`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor={`hsl(${hue} 55% 88%)`} />
          <stop offset="1" stopColor={`hsl(${(hue + 40) % 360} 45% 72%)`} />
        </linearGradient>
      </defs>
      <rect width="400" height="400" fill={`url(#g${product.id}${size})`} />
      <circle cx="200" cy="205" r="120" fill="white" opacity="0.35" />
      <text x="200" y="250" textAnchor="middle" fontSize="150">{icon}</text>
    </svg>
  );
}

export function Stars({ rating, count, small = false }) {
  const full = Math.round(rating * 2) / 2;
  return (
    <span className={`stars${small ? " small" : ""}`} aria-label={`Rated ${rating} out of 5`} title={`${rating} out of 5`}>
      <span className="star-row" aria-hidden="true">
        {[1, 2, 3, 4, 5].map(n => <span key={n} className={n <= full ? "on" : n - 0.5 === full ? "half" : ""}>★</span>)}
      </span>
      {count !== undefined && <span className="count">{count.toLocaleString("en-US")}</span>}
    </span>
  );
}

export function Price({ product, big = false }) {
  const off = product.listPrice ? Math.round((1 - product.price / product.listPrice) * 100) : 0;
  return (
    <span className={`price${big ? " big" : ""}`}>
      <b>{money(product.price)}</b>
      {product.listPrice && <s aria-label={`was ${money(product.listPrice)}`}>{money(product.listPrice)}</s>}
      {off > 0 && <em className="deal">-{off}%</em>}
    </span>
  );
}

export function ProductCard({ product }) {
  const { state, dispatch, toast } = useStore();
  const [menu, setMenu] = useState(null);
  const closeMenu = useCallback(() => setMenu(null), []);
  const wished = state.wishlist.includes(product.id);
  const compare = () => window.open(`/compare?ids=${product.id},${(product.id % 48) + 1}`, "_blank");
  const choices = [
    ["Open in a new tab", () => window.open(`/product/${product.id}`, "_blank")],
    [wished ? "Remove from wishlist" : "Add to wishlist", () => { dispatch({ type: "wish", id: product.id }); toast(wished ? "Removed from your wishlist" : "Saved to your wishlist"); }],
    ["Compare with similar", compare],
    ["Copy link", () => { navigator.clipboard?.writeText(`${location.origin}/product/${product.id}`); toast("Link copied"); }],
  ];
  return (
    <article className="card" data-testid="product-card" onContextMenu={event => { event.preventDefault(); setMenu({ x: event.clientX, y: event.clientY }); }}>
      <Link to={`/product/${product.id}`} className="card-art" aria-label={product.title} tabIndex={-1}><Art product={product} /></Link>
      <button type="button" className={`heart${wished ? " on" : ""}`} aria-pressed={wished} aria-label={`${wished ? "Remove" : "Save"} ${product.title} ${wished ? "from" : "to"} wishlist`}
        onClick={() => { dispatch({ type: "wish", id: product.id }); toast(wished ? "Removed from your wishlist" : "Saved to your wishlist"); }}>♥</button>
      <div className="card-body">
        <Link to={`/product/${product.id}`} className="card-title">{product.title}</Link>
        <div className="card-brand">{product.brand}</div>
        <Stars rating={product.rating} count={product.reviews} small />
        <Price product={product} />
        <div className="card-meta">
          {product.stock === 0 ? <span className="out">Out of stock</span> : product.stock < 5 ? <span className="low">Only {product.stock} left</span> : <span className="in">In stock</span>}
          {product.prime && <span className="fast">⚡ Fast delivery</span>}
        </div>
      </div>
      {menu && <ContextMenu at={menu} choices={choices} close={closeMenu} label={`Options for ${product.title}`} />}
    </article>
  );
}

export function ContextMenu({ at, choices, close, label }) {
  const box = useRef(null);
  useEffect(() => {
    const away = event => !box.current?.contains(event.target) && close();
    const key = event => event.key === "Escape" && close();
    setTimeout(() => window.addEventListener("click", away));
    window.addEventListener("keydown", key);
    box.current?.querySelector("button")?.focus();
    return () => { window.removeEventListener("click", away); window.removeEventListener("keydown", key); };
  }, [close]);
  return (
    <div className="context-menu" role="menu" aria-label={label} ref={box} style={{ left: at.x, top: at.y }}>
      {choices.map(([name, act]) => <button key={name} type="button" role="menuitem" onClick={() => { act(); close(); }}>{name}</button>)}
    </div>
  );
}

function Departments() {
  const [open, setOpen] = useState(false);
  const location = useLocation();
  useEffect(() => setOpen(false), [location]);
  return (
    <div className="departments" onMouseEnter={() => setOpen(true)} onMouseLeave={() => setOpen(false)}>
      <button type="button" className="departments-button" aria-expanded={open} aria-haspopup="true" onClick={() => setOpen(o => !o)}>☰ Departments</button>
      {open && (
        <nav className="mega" aria-label="All departments">
          {DEPARTMENTS.map(d => (
            <Link key={d.id} to={`/search?department=${d.id}`} className="mega-item">
              <span className="mega-icon" aria-hidden="true">{d.icon}</span>
              <span><b>{d.name}</b><small>{d.blurb}</small></span>
            </Link>
          ))}
          <div className="mega-foot">
            <Link to="/search?deals=1">Today's deals</Link>
            <Link to="/sell">Sell on Mirkwood</Link>
            <Link to="/help">Help & returns</Link>
          </div>
        </nav>
      )}
    </div>
  );
}

function Search() {
  const navigate = useNavigate(), location = useLocation();
  const params = new URLSearchParams(location.search);
  const [words, setWords] = useState(params.get("q") || "");
  const [department, setDepartment] = useState(params.get("department") || "");
  useEffect(() => { setWords(params.get("q") || ""); setDepartment(params.get("department") || ""); }, [location.search]);
  const go = event => {
    event.preventDefault();
    const query = new URLSearchParams();
    if (words.trim()) query.set("q", words.trim());
    if (department) query.set("department", department);
    navigate(`/search?${query}`);
  };
  return (
    <form className="search" role="search" onSubmit={go}>
      <select aria-label="Search in" value={department} onChange={event => setDepartment(event.target.value)}>
        <option value="">All departments</option>
        {DEPARTMENTS.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
      </select>
      <input type="search" aria-label="Search Mirkwood Market" placeholder="Search for cloaks, kettles, maps…" value={words} onChange={event => setWords(event.target.value)} />
      <button type="submit" aria-label="Search">🔍</button>
    </form>
  );
}

export function Header() {
  const { state } = useStore();
  const { count } = totals(state);
  return (
    <header className="top">
      <div className="top-row">
        <Link to="/" className="logo" aria-label="Mirkwood Market home"><span className="logo-mark">▲</span> Mirkwood<span>Market</span></Link>
        <Departments />
        <Search />
        <nav className="top-links" aria-label="Account">
          {state.user ? <Link to="/account" className="top-link"><small>Hello, {state.user.name.split(" ")[0]}</small><b>Your account</b></Link>
            : <Link to="/signin" className="top-link"><small>Hello, sign in</small><b>Account</b></Link>}
          <Link to="/account#orders" className="top-link"><small>Returns</small><b>& Orders</b></Link>
          <Link to="/wishlist" className="top-link"><small>Saved</small><b>Wishlist ({state.wishlist.length})</b></Link>
          <Link to="/cart" className="cart-link" aria-label={`Cart, ${count} item${count === 1 ? "" : "s"}`}>🛒 <span className="cart-count">{count}</span> Cart</Link>
        </nav>
      </div>
      <nav className="sub-row" aria-label="Shortcuts">
        <Link to="/search?deals=1">Today's deals</Link>
        {DEPARTMENTS.map(d => <Link key={d.id} to={`/search?department=${d.id}`}>{d.name}</Link>)}
        <NavLink to="/sell">Sell</NavLink>
        <NavLink to="/help">Help</NavLink>
      </nav>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="foot">
      <button type="button" className="back-top" onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>Back to top</button>
      <div className="foot-cols">
        <div><h4>Get to know us</h4><Link to="/help">About Mirkwood Market</Link><Link to="/help#careers">Careers</Link></div>
        <div><h4>Make money with us</h4><Link to="/sell">Sell your goods</Link><Link to="/seller/bag-end">A seller's shop</Link></div>
        <div><h4>Let us help you</h4><Link to="/account#orders">Your orders</Link><Link to="/help#returns">Returns & replacements</Link><Link to="/help#shipping">Shipping rates</Link></div>
      </div>
      <p className="fine">© 2026 Mirkwood Market, a test shop for Gandalf. No real money changes hands.</p>
    </footer>
  );
}

export function Toasts() {
  const { toasts } = useStore();
  return (
    <div className="toasts" role="status" aria-live="polite">
      {toasts.map(t => <div key={t.id} className={`toast ${t.kind}`}>{t.text}</div>)}
    </div>
  );
}

export function Crumbs({ trail }) {
  return (
    <nav className="crumbs" aria-label="Breadcrumb">
      <Link to="/">Home</Link>
      {trail.map(([name, to]) => <span key={name}> › {to ? <Link to={to}>{name}</Link> : <span aria-current="page">{name}</span>}</span>)}
    </nav>
  );
}
