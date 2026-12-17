// The catalogue: departments, sellers and 48 products, made in code so the shop needs no network.

export const DEPARTMENTS = [
  { id: "electronics", name: "Electronics", icon: "🎧", blurb: "Headphones, speakers, chargers and more" },
  { id: "home", name: "Home & Kitchen", icon: "🫖", blurb: "Cookware, lamps and everything cosy" },
  { id: "books", name: "Books", icon: "📚", blurb: "Maps, histories and tales by the fire" },
  { id: "fashion", name: "Fashion", icon: "🧥", blurb: "Cloaks, boots and travelling wear" },
  { id: "sports", name: "Sports & Outdoors", icon: "🥾", blurb: "Packs, tents and walking gear" },
  { id: "toys", name: "Toys & Games", icon: "🎲", blurb: "Puzzles, boards and dragons" },
];

export const SELLERS = [
  { id: "bag-end", name: "Bag End Goods", since: 2015, rating: 4.9, place: "Hobbiton, The Shire", about: "Small-batch goods for comfortable homes, packed by hand." },
  { id: "erebor", name: "Erebor Electronics", since: 2011, rating: 4.6, place: "The Lonely Mountain", about: "Dwarf-made gadgets, built to outlast their owners." },
  { id: "rivendell", name: "Rivendell Books", since: 2009, rating: 4.8, place: "Imladris", about: "Rare and new books, maps and lore, carefully shipped." },
  { id: "bree", name: "The Prancing Pony Outfitters", since: 2018, rating: 4.4, place: "Bree", about: "Everything a traveller needs before the road." },
  { id: "dale", name: "Dale Toyworks", since: 2013, rating: 4.7, place: "Dale", about: "Wind-up dragons, puzzles and games of every kind." },
];

const ROWS = [
  // department, title, brand, price, listPrice, rating, reviews, icon, seller, extra
  ["electronics", "Lonely Mountain Noise-Cancelling Headphones", "Erebor", 189.99, 249.99, 4.7, 2841, "🎧", "erebor", { colors: ["Midnight", "Silver", "Forest"] }],
  ["electronics", "Arkenstone Wireless Speaker", "Erebor", 129.0, 149.0, 4.5, 1210, "🔊", "erebor", { colors: ["Stone", "Gold"] }],
  ["electronics", "Palantír 4K Webcam", "Orthanc Optics", 89.5, null, 3.9, 640, "📷", "erebor", {}],
  ["electronics", "Mithril Fast Charger 65W", "Erebor", 39.99, 54.99, 4.8, 5320, "🔌", "erebor", { colors: ["White", "Black"] }],
  ["electronics", "Elven Glow Desk Lamp", "Lothlórien Light", 59.0, null, 4.6, 980, "💡", "bag-end", { colors: ["Silver", "Brass"] }],
  ["electronics", "Ent-Slow Smart Watch", "Fangorn Labs", 219.0, 279.0, 4.2, 1502, "⌚", "erebor", { colors: ["Bark", "Moss", "Ash"] }],
  ["electronics", "Courier Raven Drone", "Orthanc Optics", 349.0, 399.0, 4.0, 311, "🚁", "erebor", {}],
  ["electronics", "Dwarven Mechanical Keyboard", "Erebor", 119.99, null, 4.9, 2260, "⌨️", "erebor", { colors: ["Iron", "Copper"] }],
  ["home", "Shire Copper Kettle", "Bag End", 64.0, 79.0, 4.8, 1844, "🫖", "bag-end", { colors: ["Copper", "Cream"] }],
  ["home", "Second Breakfast Pan Set (3 pieces)", "Bag End", 99.0, 139.0, 4.7, 902, "🍳", "bag-end", {}],
  ["home", "Hearthside Wool Throw", "Bree Weavers", 48.5, null, 4.6, 733, "🧶", "bag-end", { colors: ["Oat", "Moss", "Rust"] }],
  ["home", "Round Green Door Mat", "Bag End", 24.99, null, 4.5, 2210, "🚪", "bag-end", {}],
  ["home", "Lantern of Eärendil", "Lothlórien Light", 72.0, 90.0, 4.9, 415, "🏮", "bag-end", {}],
  ["home", "Pantry Jar Set, Glass (6)", "Bag End", 34.0, null, 4.3, 1288, "🫙", "bag-end", {}],
  ["home", "Pipe-weed Scented Candle", "Old Toby & Co.", 18.0, 22.0, 4.1, 3004, "🕯️", "bag-end", {}],
  ["home", "Oak Mathom Shelf", "Bree Weavers", 129.0, null, 4.4, 207, "🪵", "bag-end", { colors: ["Oak", "Walnut"] }],
  ["books", "There and Back Again (Illustrated)", "Rivendell Press", 29.99, 39.99, 4.9, 12880, "📕", "rivendell", { formats: ["Hardcover", "Paperback", "Ebook"] }],
  ["books", "A Map of Middle-earth, Folded", "Rivendell Press", 14.0, null, 4.7, 3301, "🗺️", "rivendell", {}],
  ["books", "The Red Book of Westmarch", "Rivendell Press", 54.0, 65.0, 4.8, 2104, "📖", "rivendell", { formats: ["Hardcover", "Ebook"] }],
  ["books", "Elvish for Travellers", "Lindon Books", 19.5, null, 4.4, 860, "📘", "rivendell", { formats: ["Paperback", "Ebook"] }],
  ["books", "Herbs of Ithilien", "Lindon Books", 24.0, null, 4.6, 512, "🌿", "rivendell", { formats: ["Hardcover", "Paperback"] }],
  ["books", "The Silmarillion Companion", "Rivendell Press", 34.5, 42.0, 4.5, 1777, "📗", "rivendell", { formats: ["Hardcover", "Paperback", "Ebook"] }],
  ["books", "Riddles in the Dark", "Misty Mountain Media", 12.99, null, 4.2, 4390, "❓", "rivendell", { formats: ["Paperback", "Ebook"] }],
  ["books", "Songs of the Long Night", "Lindon Books", 16.0, null, 4.0, 221, "🎼", "rivendell", { formats: ["Paperback"] }],
  ["fashion", "Elven Grey Travelling Cloak", "Lothlórien", 119.0, 159.0, 4.8, 2650, "🧥", "bree", { sizes: ["XS", "S", "M", "L", "XL"], colors: ["Grey", "Green"] }],
  ["fashion", "Ranger's Leather Boots", "Bree Outfitters", 139.0, null, 4.6, 1980, "🥾", "bree", { sizes: ["38", "39", "40", "41", "42", "43", "44", "45"], colors: ["Brown", "Black"] }],
  ["fashion", "Mithril Link Vest", "Erebor", 299.0, 349.0, 4.9, 87, "🦺", "erebor", { sizes: ["S", "M", "L"] }],
  ["fashion", "Hobbit Waistcoat, Brass Buttons", "Bag End", 59.0, null, 4.5, 640, "🎽", "bag-end", { sizes: ["XS", "S", "M", "L"], colors: ["Mustard", "Bottle green"] }],
  ["fashion", "Wizard's Wide-Brim Hat", "Isengard Tailors", 44.0, 55.0, 4.3, 1310, "🎩", "bree", { sizes: ["S/M", "L/XL"], colors: ["Grey", "White"] }],
  ["fashion", "Silk Scarf of the Grey Havens", "Lindon", 38.0, null, 4.4, 402, "🧣", "bree", { colors: ["Sea", "Pearl"] }],
  ["fashion", "Horse-lord's Riding Gloves", "Rohan Leather", 49.0, null, 4.6, 718, "🧤", "bree", { sizes: ["S", "M", "L", "XL"] }],
  ["fashion", "Evenstar Pendant", "Imladris Jewels", 89.0, 110.0, 4.7, 1525, "💎", "rivendell", {}],
  ["sports", "Fellowship 40L Hiking Pack", "Bree Outfitters", 149.0, 189.0, 4.8, 3120, "🎒", "bree", { colors: ["Moss", "Slate", "Ember"] }],
  ["sports", "Two-Walker Trekking Poles", "Bree Outfitters", 69.0, null, 4.5, 1407, "🦯", "bree", {}],
  ["sports", "Weathertop 2-Person Tent", "Bree Outfitters", 239.0, 299.0, 4.6, 860, "⛺", "bree", {}],
  ["sports", "Lembas Trail Bars (24)", "Lothlórien", 36.0, null, 4.9, 6650, "🍪", "bree", {}],
  ["sports", "Misty Mountains Down Sleeping Bag", "Erebor", 199.0, null, 4.7, 532, "🛌", "bree", { sizes: ["Regular", "Long"] }],
  ["sports", "Bow of the Galadhrim (Recurve)", "Lothlórien", 179.0, 210.0, 4.8, 290, "🏹", "bree", {}],
  ["sports", "River Anduin Kayak Paddle", "Gondor Marine", 84.0, null, 4.2, 177, "🛶", "bree", {}],
  ["sports", "Rohirrim Water Bottle 1L", "Rohan Leather", 22.0, 28.0, 4.4, 2876, "🧴", "bree", { colors: ["Gold", "Green", "White"] }],
  ["toys", "Wind-up Dragon of Dale", "Dale Toyworks", 34.99, 44.99, 4.8, 3388, "🐉", "dale", { colors: ["Red", "Gold"] }],
  ["toys", "Battle of Five Armies Board Game", "Dale Toyworks", 59.0, null, 4.7, 1945, "🎲", "dale", {}],
  ["toys", "Fireworks Kit for Young Wizards", "Gandalf's Wonders", 29.0, 35.0, 4.1, 980, "🎆", "dale", {}],
  ["toys", "1000-piece Puzzle: Rivendell", "Dale Toyworks", 24.0, null, 4.6, 1702, "🧩", "dale", {}],
  ["toys", "Plush Pony (Bill)", "Dale Toyworks", 21.5, null, 4.9, 4120, "🐴", "dale", { colors: ["Brown", "Grey"] }],
  ["toys", "Barrel Rider Bath Boat", "Lake-town Toys", 16.0, 19.0, 4.3, 560, "🛢️", "dale", {}],
  ["toys", "Ent Building Blocks (220)", "Fangorn Labs", 49.0, null, 4.5, 1188, "🧱", "dale", {}],
  ["toys", "Riddle Cards for the Road", "Misty Mountain Media", 12.0, null, 4.4, 2033, "🃏", "dale", {}],
];

const ABOUT = {
  electronics: "Built to last and tested in the deepest halls. Comes with a two-year warranty and free returns within 30 days.",
  home: "Made for slow mornings and long suppers. Easy to clean and gentle on the hearth.",
  books: "Printed on acid-free paper with a sewn binding, so it lies flat and lasts for generations.",
  fashion: "Cut for long roads and changing weather. Machine washable at 30°C unless the label says otherwise.",
  sports: "Field-tested from the Shire to the Misty Mountains. Light, tough and repairable.",
  toys: "For ages 6 and up. Contains small parts. Dragon not included unless the title says so.",
};

const hash = text => [...text].reduce((sum, letter) => (sum * 31 + letter.charCodeAt(0)) >>> 0, 7);

export const PRODUCTS = ROWS.map(([department, title, brand, price, listPrice, rating, reviews, icon, seller, extra], index) => {
  const id = index + 1, seed = hash(title);
  return {
    id, department, title, brand, price, listPrice, rating, reviews, icon, seller,
    colors: extra.colors || [], sizes: extra.sizes || [], formats: extra.formats || [],
    stock: seed % 9 === 0 ? 0 : seed % 7 === 0 ? 3 : 20 + (seed % 60),
    prime: seed % 3 !== 0,
    hue: seed % 360,
    added: `2026-${String(1 + (seed % 11)).padStart(2, "0")}-${String(1 + (seed % 27)).padStart(2, "0")}`,
    about: ABOUT[department],
    bullets: [
      `${brand} quality, sold by ${SELLERS.find(s => s.id === seller).name}`,
      seed % 2 ? "Ships in 1–2 days from our nearest warehouse" : "Handmade to order; ships in 3–5 days",
      `Rated ${rating} out of 5 by ${reviews.toLocaleString("en-US")} customers`,
      extra.sizes ? "Free size exchanges for 60 days" : "Free returns for 30 days",
    ],
    specs: [
      ["Brand", brand],
      ["Weight", `${(0.2 + (seed % 40) / 10).toFixed(1)} kg`],
      ["Made in", ["The Shire", "Erebor", "Lothlórien", "Bree", "Dale", "Gondor"][seed % 6]],
      ["Item number", `MM-${String(id).padStart(4, "0")}-${seed % 1000}`],
    ],
  };
});

export const byId = id => PRODUCTS.find(product => product.id === Number(id));
export const sellerOf = product => SELLERS.find(seller => seller.id === product.seller);
export const departmentOf = id => DEPARTMENTS.find(department => department.id === id);
export const brands = list => [...new Set(list.map(product => product.brand))].sort();

const NAMES = ["Samwise G.", "Rosie C.", "Merry B.", "Pippin T.", "Éowyn of Rohan", "Faramir", "Bilbo B.", "Galadriel", "Legolas", "Gimli son of Glóin", "Arwen", "Barliman B."];
const SAYINGS = [
  ["Worth every coin", "Arrived quickly and it is exactly as pictured. I would buy it again without a second thought."],
  ["Good, not perfect", "Does the job well. The finish is a little rougher than I hoped, but it has held up on the road."],
  ["A gift that delighted", "Bought it for my uncle's eleventy-first birthday. He hasn't put it down since."],
  ["Sturdy and handsome", "You can tell it was made with care. Heavier than expected, in a good way."],
  ["Smaller than it looks", "Check the measurements: it is smaller than the photos suggest. Otherwise lovely."],
  ["Customer service was kind", "Mine came damaged and the seller sent a new one the same day, no questions."],
];

export function reviewsOf(product) {
  const seed = hash(product.title);
  return Array.from({ length: 6 }, (_, at) => {
    const [title, text] = SAYINGS[(seed + at) % SAYINGS.length];
    return {
      id: `${product.id}-${at}`, who: NAMES[(seed + at * 5) % NAMES.length], title, text,
      stars: Math.max(2, Math.min(5, Math.round(product.rating + ((seed >>> at) % 3) - 1))),
      date: `2026-${String(1 + ((seed + at) % 11)).padStart(2, "0")}-${String(1 + ((seed * (at + 1)) % 27)).padStart(2, "0")}`,
      helpful: (seed >>> (at + 2)) % 90, verified: (seed + at) % 4 !== 0,
    };
  });
}

export const SHIPPING = [
  { id: "standard", name: "Standard", days: "5–7 business days", price: 4.99, freeOver: 50 },
  { id: "express", name: "Express", days: "2 business days", price: 12.99 },
  { id: "eagle", name: "Great Eagle Next Day", days: "Tomorrow by 9 pm", price: 24.99 },
];

export const COUPONS = { FELLOWSHIP10: { off: 0.1, label: "10% off your order" }, SECONDBREAKFAST: { off: 0.15, label: "15% off Home & Kitchen", department: "home" } };

export const COUNTRIES = ["United States", "Canada", "United Kingdom", "Ireland", "New Zealand", "Australia", "Germany", "France", "Portugal", "Japan"];
export const STATES = { "United States": ["California", "New York", "Texas", "Washington", "Oregon", "Massachusetts"], Canada: ["Ontario", "Quebec", "British Columbia", "Alberta"] };
export const TAX = 0.08;

export const money = value => `$${Number(value).toFixed(2)}`;
