# Al Rida — Bekaa Valley growers

Website for **Al Rida (الرضا)**, a family farm in Lebanon's Bekaa Valley selling peaches, apples, pears, grapes, onions and potatoes: fresh, frozen, and grapes for wineries.

> **Demo version.** Prices, contact details, the family story, partners and the availability calendar are example data. Replace them before using the site publicly.

## What the site does

- Scrolling story through the farm year, with a drawn Bekaa landscape that changes season by season
- Arabic (right-to-left), French and English, switchable from the header
- Basket with + / − counters, fruit boxes (surprise gift box, clearance box) and a small "tap a fruit" game
- Orders are sent as a ready-written **WhatsApp** message; payment is **cash on delivery**
- Separate section for trade buyers and wineries, with a quote request sent on WhatsApp

## Files

| Path | What it is |
|---|---|
| `index.html` | The whole website in one file: open it in any browser, email it, or upload it to any web host. Preact and htm, the two small libraries it uses, are included inside the file |
| `licenses/` | Licences of Preact (MIT) and htm (Apache-2.0) |
| `source/Main.dc.html` | The original design file the site is generated from |
| `build.py` | Regenerates the page from the design file (`python3 build.py source/Main.dc.html > index.html`); the output loads the libraries from a `vendor/` folder, so re-inline them for a single-file version |

## Updating the business details

In `index.html` (and `source/Main.dc.html`), search for **BUSINESS SETTINGS** near the top of the script:

- `whatsapp`: WhatsApp number, digits only, starting with 961
- `phone`: phone number as shown on the page
- `instagram`: Instagram handle

Prices are set per product just below (`price` in USD, `unit`: kg, pack or box). Texts in the three languages are in the `T` object (`en`, `fr`, `ar`).
