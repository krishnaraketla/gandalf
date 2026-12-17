import { useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Crumbs, ProductCard } from "../components.jsx";
import { DEPARTMENTS, PRODUCTS, brands, departmentOf } from "../data.js";

const PER_PAGE = 12;
const SORTS = [["featured", "Featured"], ["price-low", "Price: low to high"], ["price-high", "Price: high to low"], ["rating", "Average customer review"], ["newest", "Newest arrivals"]];

export default function Search() {
  const [params, setParams] = useSearchParams();
  const q = (params.get("q") || "").trim(), department = params.get("department") || "";
  const picked = params.getAll("brand"), rating = Number(params.get("rating") || 0), sort = params.get("sort") || "featured";
  const min = params.get("min") || "", max = params.get("max") || "", page = Math.max(1, Number(params.get("page") || 1));
  const [loading, setLoading] = useState(true);
  const [low, setLow] = useState(min), [high, setHigh] = useState(max);
  const [view, setView] = useState("grid");

  useEffect(() => {  // every new search takes a moment, as a real one would
    setLoading(true);
    const done = setTimeout(() => setLoading(false), 700);
    return () => clearTimeout(done);
  }, [params.toString()]);
  useEffect(() => { setLow(min); setHigh(max); }, [min, max]);

  const change = (updates, keepPage = false) => {
    const next = new URLSearchParams(params);
    for (const [key, value] of Object.entries(updates)) {
      next.delete(key);
      for (const one of [].concat(value)) if (one !== "" && one !== null && one !== false && one !== undefined) next.append(key, one);
    }
    if (!keepPage) next.delete("page");
    setParams(next);
  };

  const inDepartment = useMemo(() => PRODUCTS.filter(p => (!department || p.department === department)
    && (!q || `${p.title} ${p.brand} ${p.department}`.toLowerCase().includes(q.toLowerCase()))), [department, q]);
  const found = useMemo(() => {
    let list = inDepartment.filter(p => (!picked.length || picked.includes(p.brand)) && p.rating >= rating
      && (!min || p.price >= Number(min)) && (!max || p.price <= Number(max))
      && (!params.get("stock") || p.stock > 0) && (!params.get("fast") || p.prime) && (!params.get("deals") || p.listPrice));
    const by = { "price-low": (a, b) => a.price - b.price, "price-high": (a, b) => b.price - a.price, rating: (a, b) => b.rating - a.rating || b.reviews - a.reviews,
      newest: (a, b) => b.added.localeCompare(a.added), featured: (a, b) => b.reviews * b.rating - a.reviews * a.rating }[sort];
    return [...list].sort(by);
  }, [inDepartment, params.toString()]);

  const pages = Math.max(1, Math.ceil(found.length / PER_PAGE)), shown = found.slice((page - 1) * PER_PAGE, page * PER_PAGE);
  const where = department ? departmentOf(department)?.name : "All departments";
  const heading = q ? `Results for “${q}”` : params.get("deals") ? "Today's deals" : where;

  return (
    <div className="search-page">
      <Crumbs trail={[[where, department ? `/search?department=${department}` : "/search"], ...(q ? [[`“${q}”`]] : [])]} />
      <div className="search-layout">
        <aside className="filters" aria-label="Filters">
          <h2>Department</h2>
          <ul className="plain">
            <li><Link to={`/search${q ? `?q=${encodeURIComponent(q)}` : ""}`} aria-current={department ? undefined : "true"}>All departments</Link></li>
            {DEPARTMENTS.map(d => <li key={d.id}><Link to={`/search?department=${d.id}${q ? `&q=${encodeURIComponent(q)}` : ""}`} aria-current={department === d.id ? "true" : undefined}>{d.name}</Link></li>)}
          </ul>

          <h2>Customer review</h2>
          <fieldset className="plain">
            <legend className="sr">Customer review</legend>
            {[[4, "4 stars & up"], [3, "3 stars & up"], [0, "Any rating"]].map(([stars, label]) => (
              <label key={stars} className="check"><input type="radio" name="rating" checked={rating === stars} onChange={() => change({ rating: stars || "" })} /> {label}</label>
            ))}
          </fieldset>

          <h2>Brand</h2>
          <fieldset className="plain">
            <legend className="sr">Brand</legend>
            {brands(inDepartment).map(brand => (
              <label key={brand} className="check">
                <input type="checkbox" checked={picked.includes(brand)} onChange={event => change({ brand: event.target.checked ? [...picked, brand] : picked.filter(b => b !== brand) })} /> {brand}
              </label>
            ))}
          </fieldset>

          <h2>Price</h2>
          <form className="price-range" onSubmit={event => { event.preventDefault(); change({ min: low, max: high }); }}>
            <label>Min price <input type="number" min="0" inputMode="decimal" placeholder="$ Min" value={low} onChange={event => setLow(event.target.value)} /></label>
            <label>Max price <input type="number" min="0" inputMode="decimal" placeholder="$ Max" value={high} onChange={event => setHigh(event.target.value)} /></label>
            <button type="submit">Go</button>
          </form>

          <h2>Availability</h2>
          <div className="switch-row">
            <span id="stock-label">In stock only</span>
            <button type="button" role="switch" aria-checked={Boolean(params.get("stock"))} aria-labelledby="stock-label" className="switch"
              onClick={() => change({ stock: params.get("stock") ? "" : "1" })}><span /></button>
          </div>
          <label className="check"><input type="checkbox" checked={Boolean(params.get("fast"))} onChange={event => change({ fast: event.target.checked ? "1" : "" })} /> Fast delivery</label>
          <label className="check"><input type="checkbox" checked={Boolean(params.get("deals"))} onChange={event => change({ deals: event.target.checked ? "1" : "" })} /> Deals only</label>
          {[...params.keys()].some(k => !["q", "department", "sort"].includes(k)) && (
            <button type="button" className="link-button" onClick={() => setParams(new URLSearchParams({ ...(q && { q }), ...(department && { department }) }))}>Clear all filters</button>
          )}
        </aside>

        <section className="results" aria-labelledby="results-heading">
          <div className="results-bar">
            <div>
              <h1 id="results-heading">{heading}</h1>
              {!loading && <p className="muted" data-testid="result-count">{found.length ? `Showing ${(page - 1) * PER_PAGE + 1}–${Math.min(page * PER_PAGE, found.length)} of ${found.length} results` : "No results"}</p>}
            </div>
            <div className="results-tools">
              <label className="sort">Sort by <select aria-label="Sort by" value={sort} onChange={event => change({ sort: event.target.value === "featured" ? "" : event.target.value })}>
                {SORTS.map(([value, name]) => <option key={value} value={value}>{name}</option>)}
              </select></label>
              <div className="view-toggle" role="group" aria-label="View">
                <button type="button" aria-pressed={view === "grid"} onClick={() => setView("grid")}>Grid</button>
                <button type="button" aria-pressed={view === "list"} onClick={() => setView("list")}>List</button>
              </div>
            </div>
          </div>

          {loading ? (
            <div className={`grid ${view}`} aria-busy="true">
              <p className="loading" role="status"><span className="spinner" /> Loading products…</p>
              {Array.from({ length: 6 }, (_, at) => <div key={at} className="skeleton" />)}
            </div>
          ) : found.length === 0 ? (
            <div className="empty">
              <h2>No results{q && ` for “${q}”`}</h2>
              <p>Try fewer words, check the spelling, or clear a filter.</p>
            </div>
          ) : (
            <>
              <div className={`grid ${view}`}>{shown.map(p => <ProductCard key={p.id} product={p} />)}</div>
              {pages > 1 && (
                <nav className="pager" aria-label="Pages">
                  <button type="button" disabled={page === 1} onClick={() => change({ page: page - 1 }, true)}>‹ Previous</button>
                  {Array.from({ length: pages }, (_, at) => at + 1).map(n => (
                    <button key={n} type="button" aria-current={n === page ? "page" : undefined} aria-label={`Page ${n}`} onClick={() => change({ page: n }, true)}>{n}</button>
                  ))}
                  <button type="button" disabled={page === pages} onClick={() => change({ page: page + 1 }, true)}>Next ›</button>
                </nav>
              )}
            </>
          )}
        </section>
      </div>
    </div>
  );
}
