import { useEffect } from "react";
import { Link, Route, Routes, useLocation } from "react-router-dom";
import { Footer, Header, Toasts } from "./components.jsx";
import Account from "./pages/Account.jsx";
import Cart from "./pages/Cart.jsx";
import Checkout from "./pages/Checkout.jsx";
import Compare from "./pages/Compare.jsx";
import Help from "./pages/Help.jsx";
import Home from "./pages/Home.jsx";
import Order from "./pages/Order.jsx";
import Product from "./pages/Product.jsx";
import Search from "./pages/Search.jsx";
import Sell from "./pages/Sell.jsx";
import Seller from "./pages/Seller.jsx";
import SignIn from "./pages/SignIn.jsx";
import Wishlist from "./pages/Wishlist.jsx";

const TITLES = { "/": "Mirkwood Market", "/cart": "Cart", "/checkout": "Checkout", "/signin": "Sign in", "/account": "Your account",
  "/wishlist": "Wishlist", "/sell": "Sell an item", "/help": "Help", "/compare": "Compare", "/search": "Search" };

function NotFound() {
  return <div className="empty"><h1>This page wandered off</h1><p>Not all those who wander are lost, but this page is.</p><Link to="/" className="button primary">Back to the market</Link></div>;
}

export default function App() {
  const { pathname } = useLocation();
  useEffect(() => {
    const name = TITLES[pathname] || (pathname.startsWith("/product/") ? "Product" : pathname.startsWith("/order/") ? "Order placed" : pathname.startsWith("/seller/") ? "Seller" : "Not found");
    document.title = name === "Mirkwood Market" ? name : `${name} · Mirkwood Market`;
  }, [pathname]);

  return (
    <>
      <a href="#main" className="skip">Skip to content</a>
      <Header />
      <main id="main">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/search" element={<Search />} />
          <Route path="/product/:id" element={<Product />} />
          <Route path="/cart" element={<Cart />} />
          <Route path="/checkout" element={<Checkout />} />
          <Route path="/order/:id" element={<Order />} />
          <Route path="/signin" element={<SignIn />} />
          <Route path="/account" element={<Account />} />
          <Route path="/wishlist" element={<Wishlist />} />
          <Route path="/sell" element={<Sell />} />
          <Route path="/seller/:id" element={<Seller />} />
          <Route path="/compare" element={<Compare />} />
          <Route path="/help" element={<Help />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <Footer />
      <Toasts />
    </>
  );
}
