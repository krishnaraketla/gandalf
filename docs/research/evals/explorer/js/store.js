// store.js: likes, saves, seen posts and theme, kept in this browser only
const store = (() => {
  const read = (k, or) => { try { return JSON.parse(localStorage.getItem('evalgram.' + k)) ?? or; } catch { return or; } };
  const write = (k, v) => { try { localStorage.setItem('evalgram.' + k, JSON.stringify(v)); } catch { /* private mode */ } };
  const sets = Object.fromEntries(['like', 'save', 'seen'].map(k => [k, new Set(read(k, []))]));
  return {
    read, write,
    has: (k, id) => sets[k].has(id),
    set(k, id, on) { on ? sets[k].add(id) : sets[k].delete(id); write(k, [...sets[k]]); },
    clear(k) { sets[k].clear(); write(k, []); },
  };
})();
