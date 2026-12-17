import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";

const QUESTIONS = [
  ["Where is my order?", "Open Your account, then Orders. Each order shows its delivery speed and has an invoice you can download."],
  ["How do returns work?", "Most items can be returned within 30 days, clothes and boots within 60. Start a return from the order page."],
  ["Which coupons can I use?", "One coupon per order. FELLOWSHIP10 takes 10% off anything; SECONDBREAKFAST takes 15% off Home & Kitchen."],
  ["Is my card safe?", "Card details are typed into Ent Pay's secure frame. Mirkwood Market only ever sees a token and the last four digits."],
  ["How do I sell something?", "Choose Sell in the header, add a title, price, photos and a description, then press List item."],
];

export default function Help() {
  const { hash } = useLocation();
  const [topic, setTopic] = useState(""), [message, setMessage] = useState(""), [sent, setSent] = useState(false);
  useEffect(() => { if (hash) document.getElementById(hash.slice(1))?.scrollIntoView(); }, [hash]);

  return (
    <div className="help-page">
      <h1>Help & customer service</h1>
      <section aria-labelledby="faq">
        <h2 id="faq">Common questions</h2>
        {QUESTIONS.map(([q, a]) => <details key={q} className="faq"><summary>{q}</summary><p>{a}</p></details>)}
      </section>
      <section id="account" aria-labelledby="account-heading" className="box">
        <h2 id="account-heading">Accounts</h2>
        <p>Signing in takes your email, your password and a 6-digit code we text to your phone. The demo shopper is shopper@example.com with the password correct-horse.</p>
      </section>
      <section aria-labelledby="contact" className="box">
        <h2 id="contact">Contact us</h2>
        {sent ? <p role="status">Thanks, we'll reply within a day.</p> : (
          <form onSubmit={event => { event.preventDefault(); if (topic && message.trim()) setSent(true); }}>
            <label className="field">Topic
              <select value={topic} onChange={event => setTopic(event.target.value)}>
                <option value="">Choose a topic</option>
                {["An order", "A return", "Payment", "Selling", "Something else"].map(t => <option key={t}>{t}</option>)}
              </select>
            </label>
            <label className="field">How can we help? <textarea rows="4" value={message} onChange={event => setMessage(event.target.value)} /></label>
            <button type="submit" className="button" disabled={!topic || !message.trim()}>Send message</button>
          </form>
        )}
      </section>
      <section id="terms" aria-labelledby="terms-heading" className="box">
        <h2 id="terms-heading">Terms of sale</h2>
        <p>Prices include the seller's handling. Tax is charged at 8%. Orders may be cancelled until they ship. Mirkwood Market is a demonstration shop: nothing is ever charged or delivered.</p>
      </section>
    </div>
  );
}
