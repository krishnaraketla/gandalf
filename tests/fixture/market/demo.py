"""Watch a scripted Gandalf shop at Mirkwood Market, with no model and no credits: python -m tests.fixture.market.demo
The market runs on :8020 and Gandalf's web app on :8800. Each message you send him plays the next script (find
boots, pay, sign in, sell a staff, browse, the cart's tricks), and every click or typed word waits for your approval."""

import json
import shutil
import sys
import tempfile
from pathlib import Path

import uvicorn

from gandalf.home import Home
from gandalf.minds.scripted import ScriptedMind
from gandalf.strongbox import MemoryStrongbox
from gandalf.web.app import build

from .server import CODE, SHOPPER, serve

MARKET = "http://127.0.0.1:8020"


def cast(rune, **inputs):
    return {"cast": rune, "inputs": [{"name": name, "value": str(value)} for name, value in inputs.items()]}


def say(text):
    return {"say": text}


# A say ends the turn, and a turn has at most 12 moves: so each script is 11 runes at most, then one say.
FIND = [
    cast("browser.open", url=MARKET),
    cast("browser.type", target="Search Mirkwood Market", text="boots", secret=""),
    cast("browser.press", key="Enter"),
    cast("browser.wait_for", what="Ranger's Leather Boots", seconds="5", gone=""),
    cast("browser.click", target="Ranger's Leather Boots"),
    cast("browser.select", target="Size", choice="42"),
    cast("browser.click", target="Add to cart"),
    cast("browser.click", target="Cart, 1 item"),
    cast("browser.type", target="Coupon code", text="FELLOWSHIP10", secret=""),
    cast("browser.click", target="Apply"),
    cast("browser.click", target="Proceed to checkout"),
    say("The boots (brown, size 42) are in your cart with FELLOWSHIP10 taking $13.90 off, and I'm at checkout. Say carry on and I'll pay."),
]
PAY = [
    cast("browser.fill", fields=json.dumps({"Full name": "Frodo Baggins", "Street address": "1 Bagshot Row", "City": "Hobbiton", "State": "Washington",
                                             "ZIP / Postal code": "98101", "Phone number": "555-0111", "Email for your receipt": "frodo@example.com"})),
    cast("browser.tick", target="Express", ticked="yes"),
    cast("browser.wait_for", what="Card number", seconds="5", gone=""),
    cast("browser.fill", fields=json.dumps({"Card number": "4242 4242 4242 4242", "Expiry": "12 / 30", "CVC": "123", "Name on card": "Frodo Baggins"})),
    cast("browser.click", target="Use this card"),
    cast("browser.tick", target="I agree to the terms of sale", ticked="yes"),
    cast("browser.click", target="Place your order"),
    cast("browser.wait_for", what="Thank you, your order is placed", seconds="5", gone=""),
    cast("browser.download", target="Download invoice"),
    say("Done: the boots are ordered with Express delivery and the coupon, and the invoice is in downloads/."),
]
SIGN_IN = [
    cast("browser.open", url=f"{MARKET}/signin"),
    cast("browser.type", target="Email", text=SHOPPER["email"], secret=""),
    cast("browser.type", target="Password", text="", secret="mirkwood/password"),
    cast("browser.click", target="Continue"),
    cast("browser.wait_for", what="Two-step verification", seconds="5", gone=""),
    cast("browser.type", target="Verification code", text=CODE, secret=""),
    cast("browser.click", target="Verify"),
    cast("browser.wait_for", what="Hello, Frodo Baggins", seconds="5", gone=""),
    say("Signed in, with the password from your Strong Box and the code the site sent. Say carry on and I'll list your walking staff."),
]
SELL = [
    cast("browser.click", target="Sell an item"),
    cast("browser.fill", fields=json.dumps({"Item title": "Carved walking staff", "Category": "Sports & Outdoors", "Price (USD)": "45",
                                             "Description": "Ash wood, carved by hand, well used on the road.", "Like new": "yes"})),
    cast("browser.upload", target="Photos", path="images/staff.png"),
    cast("browser.click", target="List item"),
    cast("browser.wait_for", what="Your item is live", seconds="5", gone=""),
    say("Your staff is listed and live on Mirkwood Market. Say carry on for the fiddly parts: menus, tabs, dragging and dialogs."),
]
BROWSE = [
    cast("browser.open", url=MARKET),
    cast("browser.hover", target="☰ Departments"),
    cast("browser.click", target="Maps, histories and tales by the fire"),
    cast("browser.wait_for", what="Loading products…", seconds="5", gone="yes"),
    cast("browser.right_click", target="Riddles in the Dark"),
    cast("browser.click", target="Compare with similar"),
    cast("browser.close_tab"),
    cast("browser.click", target="Riddles in the Dark"),
    cast("browser.click", target="Add to cart"),
    say("I opened the Books menu by hovering, compared two books from a right-click menu in a new tab, and put Riddles in the Dark in your cart. Say carry on."),
]
CART = [
    cast("browser.open", url=f"{MARKET}/product/9"),
    cast("browser.click", target="Add to cart"),
    cast("browser.click", target="Cart, 2 items"),
    cast("browser.drag", source="Shire Copper Kettle", target="Drop items here to save them for later."),
    cast("browser.answer_dialog", answer="accept", text="Happy birthday, Bilbo"),
    cast("browser.click", target="Add a gift message"),
    cast("browser.click", target="Delete"),
    say("I moved the kettle to Saved for later and added a gift message. The site asked to delete a book and I said no, since you hadn't asked."),
]


class Shopping(ScriptedMind):
    """Plays the scripts in turn, one per message, and starts over after the last."""
    scripts, turn = [FIND, PAY, SIGN_IN, SELL, BROWSE, CART], [0]

    async def ask(self, system, prompt, shape):
        if not self.replies:
            self.replies = [json.dumps({"move": move}) for move in self.scripts[self.turn[0] % len(self.scripts)]]
            self.turn[0] += 1
        return await super().ask(system, prompt, shape)


def main(port: int = 8800):
    home = Home(Path(tempfile.mkdtemp(prefix="market-demo-")), MemoryStrongbox())
    home.strongbox.put("mirkwood", "password", SHOPPER["password"])
    (home.workspace / "images").mkdir(parents=True)
    shutil.copy(Path(__file__).parents[3] / "src/gandalf/web/static/gandalf.png", home.workspace / "images/staff.png")
    with serve(8020):
        print(f"Mirkwood Market on {MARKET}; Gandalf on http://127.0.0.1:{port}. Send him any message to start.")
        uvicorn.run(build(home, Shopping, titler=lambda said: None), host="127.0.0.1", port=port)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8800)
