"""Gandalf's browser runes against Mirkwood Market, a React shop: searching, choosing options, a card typed into a
payment frame, dialogs, menus that open on hover, a new tab, drag and drop, sign-in with a texted code, an upload
and a download. The shop's server keeps what it was sent, so each test checks what really happened."""

import httpx
import pytest

from test_runes_more import casting
from tests.fixture.market.server import CODE, DIST, SHOPPER, serve
from gandalf.home import Home
from gandalf.strongbox import MemoryStrongbox

pytestmark = pytest.mark.skipif(not (DIST / "index.html").exists(), reason="the market is not built: npm install && npm run build in tests/fixture/market")


@pytest.fixture(scope="module")
def market():
    with serve(slow=0.4) as url:
        yield url


@pytest.fixture
def home(tmp_path):
    return Home(tmp_path, MemoryStrongbox())


def doing(cast):
    """cast, but every rune must work: the text it said back."""
    async def go(rune, **inputs):
        ok, said = await cast(rune, **inputs)
        assert ok, f"{rune} {inputs}: {said}"
        return said
    return go


async def test_a_shopper_searches_chooses_a_size_pays_in_the_card_frame_and_downloads_the_invoice(home, market):
    async with casting(home) as cast:
        go = doing(cast)
        await go("browser.open", url=market)
        await go("browser.type", target="Search Mirkwood Market", text="boots", secret="")
        await go("browser.press", key="Enter")
        await go("browser.wait_for", what="Ranger's Leather Boots", seconds="5", gone="")
        assert "Results for “boots”" in await go("browser.read")

        assert (await go("browser.click", target="Ranger's Leather Boots")).endswith(f"Now on {market}/product/26: Product · Mirkwood Market")
        await go("browser.click", target="Add to cart")
        assert "Choose a size first." in await go("browser.read")
        await go("browser.select", target="Size", choice="42")
        await go("browser.tick", target="Black", ticked="yes")
        await go("browser.click", target="Add to cart")
        assert "Added 1 × Ranger's Leather Boots to your cart" in await go("browser.read")

        await go("browser.click", target="Cart, 1 item")
        await go("browser.type", target="Coupon code", text="FELLOWSHIP10", secret="")
        await go("browser.click", target="Apply")
        cart = await go("browser.read")
        assert "Black, 42" in cart and "Coupon FELLOWSHIP10: −$13.90" in cart

        await go("browser.click", target="Proceed to checkout")
        await go("browser.fill", fields='{"Full name": "Frodo Baggins", "Street address": "1 Bagshot Row", "City": "Hobbiton", "State": "Washington",'
                                         ' "ZIP / Postal code": "98101", "Phone number": "555-0111", "Email for your receipt": "frodo@example.com"}')
        await go("browser.tick", target="Express", ticked="yes")
        await go("browser.wait_for", what="Card number", seconds="5", gone="")
        await go("browser.fill", fields='{"Card number": "4242 4242 4242 4242", "Expiry": "12 / 30", "CVC": "123", "Name on card": "Frodo Baggins"}')
        await go("browser.click", target="Use this card")
        await go("browser.wait_for", what="Visa ending in 4242", seconds="5", gone="")
        await go("browser.tick", target="I agree to the terms of sale", ticked="yes")
        assert "$148.10" in await go("browser.read")
        assert cast.door.gate.asked == []  # the cart, the address and the card number never ask

        placed = await go("browser.click", target="Place your order")
        assert placed.endswith("confirm 'Place order for $148.10?', accepted")
        assert cast.door.gate.asked == [f"Approve this in the browser?\n  click 'Place your order'\n  on {market}/checkout"]
        await go("browser.wait_for", what="Thank you, your order is placed", seconds="5", gone="")
        number = (await go("browser.read")).split("Order number ", 1)[1].split(".", 1)[0]

        got = await go("browser.download", target="Download invoice")
        assert got.startswith(f"Downloaded downloads/invoice-{number}.csv")
        invoice = (home.workspace / f"downloads/invoice-{number}.csv").read_text()
        assert '"Ranger\'s Leather Boots","Black, 42",1,139.00' in invoice and '"Total","",,148.10' in invoice

    order = next(o for o in httpx.get(f"{market}/__orders").json() if o["id"] == number)
    assert order["items"] == [{"id": 26, "title": "Ranger's Leather Boots", "option": "Black, 42", "quantity": 1, "price": 139}]
    assert order["shipping"] | {"address2": ""} == {"name": "Frodo Baggins", "address": "1 Bagshot Row", "address2": "", "city": "Hobbiton", "country": "United States",
                                                    "state": "Washington", "zip": "98101", "phone": "555-0111", "email": "frodo@example.com"}
    assert (order["delivery"], order["coupon"], order["total"], order["payment"]["last4"]) == ("Express", "FELLOWSHIP10", 148.1, "4242")
    assert "4242 4242" not in str(order)  # the shop only ever saw a token


async def test_menus_that_open_on_hover_a_late_list_a_right_click_menu_and_links_that_open_tabs(home, market):
    async with casting(home) as cast:
        go = doing(cast)
        await go("browser.open", url=market)
        assert "Loading recommendations…" in await go("browser.read")
        assert (await go("browser.wait_for", what="Loading recommendations…", seconds="5", gone="yes")).startswith("'Loading recommendations…' is gone")

        assert "Sell on Mirkwood" not in await go("browser.read")
        await go("browser.hover", target="☰ Departments")
        assert "Sell on Mirkwood" in await go("browser.read")
        assert (await go("browser.click", target="Sell on Mirkwood")).endswith(f"Now on {market}/sell: Sell an item · Mirkwood Market")

        await go("browser.open", url=f"{market}/search?department=books")
        await go("browser.wait_for", what="Loading products…", seconds="5", gone="yes")
        await go("browser.right_click", target="Riddles in the Dark")
        assert "Compare with similar" in await go("browser.read")
        opened = await go("browser.click", target="Compare with similar")
        assert opened == f"Clicked 'Compare with similar'. That opened a new tab. Now on {market}/compare?ids=23,24: Compare · Mirkwood Market"
        assert (await go("browser.tabs")).count("\n") == 1
        assert "Compare 2 items" in await go("browser.read")
        await go("browser.close_tab")

        await go("browser.open", url=f"{market}/product/19")
        assert "That opened a new tab. Now on " + f"{market}/seller/rivendell" in await go("browser.click", target="Visit Rivendell Books (opens in a new tab)")
        assert "Rivendell Books" in await go("browser.read") and "Contact the seller" in await go("browser.read")
        await go("browser.switch_tab", number="1")

        ok, done = await cast("browser.click", target="Report this listing")
        assert ok and done.endswith("alert 'Thank you. Our team will look at this listing within a day.', closed")
        await go("browser.answer_dialog", answer="accept", text="Does it come signed?")
        await go("browser.click", target="Questions")
        await go("browser.click", target="Ask a question")
        assert "Q: Does it come signed?" in await go("browser.read")
        await go("browser.double_click", target="The Red Book of Westmarch")
        assert "Zoomed in." in await go("browser.read")


async def test_a_cart_item_is_dragged_to_saved_a_removal_is_refused_and_a_gift_message_is_typed_into_a_prompt(home, market):
    async with casting(home) as cast:
        go = doing(cast)
        for product in (23, 9):
            await go("browser.open", url=f"{market}/product/{product}")
            await go("browser.click", target="Add to cart")
        await go("browser.open", url=f"{market}/cart")
        assert "Subtotal (2 items)" in await go("browser.read")

        await go("browser.drag", source="Shire Copper Kettle", target="Drop items here to save them for later.")
        cart = await go("browser.read")
        assert "Saved for later (1)" in cart and "Subtotal (1 item)" in cart

        removed = await go("browser.click", target="Delete")
        assert removed.endswith("confirm 'Remove Riddles in the Dark from your cart?', dismissed")
        assert "Subtotal (1 item)" in await go("browser.read")  # cancelled: still there

        await go("browser.answer_dialog", answer="accept", text="Happy birthday, Bilbo")
        await go("browser.click", target="Add a gift message")
        assert "Gift message: “Happy birthday, Bilbo”" in await go("browser.read")

        await go("browser.reload")  # the cart lives in the page's storage, so it is still there
        assert "Saved for later (1)" in await go("browser.read")
        await go("browser.click", target="Move to cart")
        assert "Subtotal (2 items)" in await go("browser.read")


async def test_signing_in_takes_a_password_from_the_strong_box_and_the_code_the_site_shows(home, market):
    home.strongbox.put("mirkwood", "password", SHOPPER["password"])
    async with casting(home) as cast:
        go = doing(cast)
        await go("browser.open", url=f"{market}/signin")
        await go("browser.type", target="Email", text=SHOPPER["email"], secret="")
        assert await go("browser.type", target="Password", text="", secret="mirkwood/password") == "Typed mirkwood's password from the Strong Box into 'Password'."
        await go("browser.click", target="Continue")
        await go("browser.wait_for", what="Two-step verification", seconds="5", gone="")
        page = await go("browser.read")
        assert f"your code is {CODE}" in page and SHOPPER["password"] not in page
        await go("browser.type", target="Verification code", text=CODE, secret="")
        await go("browser.click", target="Verify")
        await go("browser.wait_for", what="Hello, Frodo Baggins", seconds="5", gone="")

        home.workspace.mkdir(parents=True, exist_ok=True)
        (home.workspace / "staff.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        await go("browser.click", target="Sell an item")
        await go("browser.fill", fields='{"Item title": "Carved walking staff", "Category": "Sports & Outdoors", "Price (USD)": "45",'
                                         ' "Description": "Ash wood, carved by hand, well used on the road.", "Like new": "yes"}')
        assert await go("browser.upload", target="Photos", path="staff.png") == f"Uploaded staff.png on {market}/sell."
        await go("browser.click", target="List item")
        await go("browser.wait_for", what="Your item is live", seconds="5", gone="")
    assert [(s["step"], s["ok"]) for s in httpx.get(f"{market}/__signins").json()][-2:] == [("password", True), ("code", True)]
    listing = httpx.get(f"{market}/__listings").json()[-1]
    assert (listing["title"], listing["category"], listing["condition"], listing["price"], listing["photos"]) == (
        "Carved walking staff", "sports", "Like new", 45, ["staff.png"])
