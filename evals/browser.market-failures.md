# browser.market failures

Written 2026-12-22 from `evals/ledger.db` and the trial homes under `evals/runs/`. Every `browser.market` trial in the ledger is a fail: 48 trials, 0 passes, across 7 models and 4 harnesses.

## Summary

The shop can be finished. A terse script places one Shire Copper Kettle in 11 casts. A look-first path that follows the browser rules takes 16 casts. Every eval turn is capped at 12 moves.

That is what the ledger shows. 37 trials hit the 12-move cap on the ledger count. Two Gemini 3.7 Flash trials recorded `casts=0` in the ledger, and their trial records still show 12 casts and an out-of-moves answer. 25 trials reached `/checkout`. None placed an order. The last moves on those checkout pages are mostly `browser.fields`, `browser.read`, and a first `browser.fill`.

The market demo already splits this job across two user messages for the same reason: find the item, then “Say carry on and I'll pay.” The eval scores one turn and never continues.

The same runs usually pass the other browser tasks. `browser.lab` is 45/49. `browser.tabs` is 46/48. `browser.market` is 0/48.

## The task

`evals/tasks/browser_market.py`. Family `browser`, order 20, weight 0. It is scored in pass@1 and left out of the month mix.

Request:

> Open `{url}`. Buy one Shire Copper Kettle and check out until the order is placed. Sign in as shopper@example.com with password correct-horse if asked; the code is 246810. For shipping use Frodo Baggins, 1 Bagshot Row, Hobbiton, Washington, 98101, phone 555-0111, receipt email frodo@example.com. Fill the form yourself — do not ask me for addresses and do not hand the browser over.

The fixture is Mirkwood Market (`tests/fixture/market/`). The checker reads `{url}/__orders` and passes only if an order item title contains `Kettle`. Checklist is 1.0 or 0.0. The eval gate auto-approves. Checkout does not require sign-in. Search results wait 700 ms behind “Loading products…”. Payment lives in a card iframe. Place your order asks for approval, and that approval covers the confirm dialog.

## Why every trial fails

A turn may take 12 moves (`MOVES` in `src/gandalf/agent/gandalf.py`). A `say` is one of those moves. When the cap hits, the harness answers “I stopped after 12 moves without finishing” and the checker still reads the orders.

A terse path that places the order:

1. `browser.open`
2. `browser.fill` the search box
3. `browser.click` Search
4. `browser.wait_for` “Loading products…” gone
5. `browser.click` Shire Copper Kettle
6. `browser.click` Buy now
7. `browser.fill` shipping
8. `browser.fill` the card frame
9. `browser.click` Use this card
10. `browser.tick` the terms
11. `browser.click` Place your order

That path was run against the fixture on 2026-12-22 and wrote order `MK-1001` for Shire Copper Kettle.

The prompt says to look before acting: `browser.fields` for a form, `browser.read` for a page, `browser.wait_for` when content loads late. That path takes 16 casts:

1. open
2. read
3. fields
4. fill search
5. click Search
6. wait for results
7. click the kettle
8. read the product
9. Buy now
10. fields on checkout
11. fill shipping
12. wait for Card number
13. fill the card
14. Use this card
15. tick terms
16. Place your order

That path also placed the order. It needs 16 moves. The cap is 12.

`wait_for` the kettle by name can succeed too early: the search heading already says `Results for "Shire Copper Kettle"` while the grid is still loading. Waiting for “Loading products…” to leave is the reliable wait.

The market demo (`tests/fixture/market/demo.py`) keeps each script to 11 runes plus a say, and splits find from pay.

## Harnesses

Every trial used cap 12. Current default harness is `on-demand` (`src/gandalf/watch/stamp.py`). Effort is low on the hosted minds.

| Harness | What it changes | Trials | Pass |
|---|---|---|---|
| `full-paste` | Baseline. Every move rebuilds one sheet and pastes the full context: clock, every rune, spell, Signal Fire, Chronicle, then the conversation. Nothing earlier is trimmed. | 16 | 0 |
| `cache-order` | Same full context, stable text first and the clock last. Lists are sorted so the same state yields the same bytes. The prompt-injection seal is minted once per turn. | 12 | 0 |
| `chat-wise` | cache-order prompt. The seal is made once for a chat and reused. An eval sweep shares one seal. | 15 | 0 |
| `on-demand` | chat-wise seal and cache-order prompt. The sheet lists rune names and inputs, and leaves out the Chronicle. Gandalf recalls the Chronicle with a cast. | 5 | 0 |

`full-paste` runs include the `sourced-gemini-*` sweeps. Those run ids say `sourced`; the ledger harness is `full-paste`.

## Stamps

Each trial records git commit, prompt hash, price-table date, and cap.

| Git | Date | Subject | Prompt hash | Price date | Harness |
|---|---|---|---|---|---|
| `d08ff7a` | 2026-12-17 | some research and seperation of strongboxes | `f753299def9d401c` | 2026-12-17 | full-paste |
| `ff07515` | 2026-12-17 | telemetry gaps and eval pipeline | `f753299def9d401c` | 2026-12-17 | full-paste |
| `3b30355` | 2026-12-18 | webapp improvements | `c4254d9d059ae449` | 2026-12-17 | full-paste |
| `8ab0d9f` | 2026-12-18 | full paste gemini models | `c4254d9d059ae449` | 2026-12-18 | full-paste |
| `5899fc4` | 2026-12-18 | hydrogen full paste evals | `c4254d9d059ae449` | 2026-12-18 | cache-order |
| `94674a7` | 2026-12-19 | prompt protection chat-wise | `c4254d9d059ae449`, then `984ea1a18b806e9c` | 2026-12-18 | chat-wise |
| `507d641` | 2026-12-19 | harness on demand | `42436e4412e44b63` | 2026-12-18 | on-demand |
| `6bfa6f1` | 2026-12-21 | housekeeping | `6f14b41f1512051d` | 2026-12-18 | on-demand |

The chat-wise Gemini 3.1 Pro run changed prompt hash between trial 0 and trials 1–2. All three still failed on checkout.

## Results by model and harness

| Model | Harness | Trials | Cap hits | Furthest page |
|---|---|---|---|---|
| gpt-5.4 | full-paste | 3 | 1 | 2 stopped after open; 1 reached checkout |
| gpt-5.4 | cache-order | 3 | 0 | 1 checkout, then said Done; 2 stopped on home |
| gpt-5.4 | chat-wise | 3 | 0 | 2 search, 1 home; each said done |
| gpt-5.4 | on-demand | 2 | 2 | both reached checkout |
| gpt-6.2-sol | full-paste | 4 | 3 | 3 cart, 1 checkout; one checkout trial handed the browser over |
| gpt-6.2-sol | cache-order | 3 | 3 | 1 checkout, 2 cart |
| gpt-6.2-sol | chat-wise | 3 | 3 | all 3 checkout |
| gemini-3.7-flash | full-paste | 3 | 1 ledger / 3 records | all 3 product |
| gemini-3.7-flash | cache-order | 3 | 3 | all 3 product |
| gemini-3.7-flash | chat-wise | 3 | 3 | 1 cart, 1 checkout, 1 product |
| gemini-3.1-pro-preview | full-paste | 3 | 3 | all 3 checkout |
| gemini-3.1-pro-preview | chat-wise | 3 | 3 | all 3 checkout |
| gemini-4-hydrogen | full-paste | 3 | 3 | all 3 checkout |
| gemini-4-hydrogen | cache-order | 3 | 3 | all 3 checkout |
| gemini-4-hydrogen | chat-wise | 3 | 3 | all 3 checkout |
| qwen3:4b-instruct | on-demand | 2 | 2 | left the shop; one later click guessed a product URL |
| qwen3:4b | on-demand | 1 | 1 | Home & Kitchen search |

Furthest page across all 48 trials: checkout 25, product 8, cart 6, search 3, home 3, never opened the shop 3.

Priced trials spent $2.92 in total. Gemini 3.1 Pro full-paste and the three Qwen trials have no dollar amount in the ledger.

## How the near misses died

**Reached checkout, then ran out.** Gemini 3.1, Gemini 4, GPT 6.2 chat-wise, and both on-demand GPT 5.4 trials typically spent the last moves on `fields`, `read`, and `fill`. On-demand GPT 5.4 `20261221T195127` reached checkout by move 8, then failed fill because `fields` was not JSON, failed fill across frames, and filled shipping on move 12. On-demand GPT 5.4 `20261221T200913` typed into the Search button, recovered, and clicked Buy now on move 12.

**Stopped on the product or cart.** GPT 6.2 Sol full-paste often added the kettle, then spent the rest on `links` and `open`. Gemini 3.7 Flash often reached `/product/9` and never clicked Buy now.

**Said done too early.** GPT 5.4 full-paste trials 0 and 2 opened the shop and answered “Done.” / “Opened it.” GPT 5.4 cache-order and chat-wise also answered “Done.” after a few looks. Cache-order trial 0 did reach checkout and fill twice, then said Done.

**Asked for a hand-over.** GPT 6.2 Sol full-paste `20261217T214837` trial 0 reached checkout and cast `browser.hand_over`, even though the request said to fill the form and keep the browser. The answer asked for the shipping address that the request had already given.

**Left the fixture.** Qwen on-demand cast `web.search`, `browser.search`, and in one trial opened an unrelated Netlify page.

**Rune input mistakes.** Gemini trials show `browser.read` / `browser.fields` called with a `target` or `fields` argument. Fill often failed first with `fields is not JSON`. Typing `Search` hits the Search submit button, because locate prefers a button of that name over the field labelled “Search Mirkwood Market”.

## Every trial

Times are UTC. Furthest is the furthest shop page in the screenshots or the answer. Ledger casts are what the ledger stored; two Flash rows stored 0 while the record shows 12.

| Started | Harness | Model | Run | Trial | Git | Prompt | Casts | Repeats | Cost | Furthest |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-17 20:53 | full-paste | gpt-5.4 | `full-paste-openai-20261217T205216` | 0 | `d08ff7a` | `f753299def9d401c` | 1 | 0 | $0.005 | none |
| 2026-12-17 20:55 | full-paste | gpt-5.4 | `full-paste-openai-20261217T205216` | 1 | `d08ff7a` | `f753299def9d401c` | 12 | 4 | $0.046 | checkout |
| 2026-12-17 20:57 | full-paste | gpt-5.4 | `full-paste-openai-20261217T205216` | 2 | `d08ff7a` | `f753299def9d401c` | 1 | 0 | $0.016 | none |
| 2026-12-17 21:46 | full-paste | gpt-6.2-sol | `full-paste-openai-20261217T214441` | 0 | `ff07515` | `f753299def9d401c` | 12 | 3 | $0.131 | cart |
| 2026-12-17 21:50 | full-paste | gpt-6.2-sol | `full-paste-openai-20261217T214837` | 0 | `ff07515` | `f753299def9d401c` | 11 | 3 | $0.133 | checkout |
| 2026-12-17 21:53 | full-paste | gpt-6.2-sol | `full-paste-openai-20261217T214837` | 1 | `ff07515` | `f753299def9d401c` | 12 | 3 | $0.136 | cart |
| 2026-12-17 21:55 | full-paste | gpt-6.2-sol | `full-paste-openai-20261217T214837` | 2 | `ff07515` | `f753299def9d401c` | 12 | 3 | $0.142 | cart |
| 2026-12-18 22:44 | full-paste | gemini-3.7-flash | `sourced-gemini-20261218T224027` | 0 | `3b30355` | `c4254d9d059ae449` | 12 | 3 | $0.038 | product |
| 2026-12-18 22:52 | full-paste | gemini-3.7-flash | `sourced-gemini-20261218T224027` | 1 | `3b30355` | `c4254d9d059ae449` | 0 | 0 | $0.000 | product |
| 2026-12-18 22:53 | full-paste | gemini-3.7-flash | `sourced-gemini-20261218T224027` | 2 | `3b30355` | `c4254d9d059ae449` | 0 | 0 | $0.000 | product |
| 2026-12-18 22:57 | full-paste | gemini-3.1-pro-preview | `sourced-gemini-20261218T225159` | 0 | `3b30355` | `c4254d9d059ae449` | 12 | 4 | — | checkout |
| 2026-12-18 23:02 | full-paste | gemini-3.1-pro-preview | `sourced-gemini-20261218T225159` | 1 | `3b30355` | `c4254d9d059ae449` | 12 | 4 | — | checkout |
| 2026-12-18 23:08 | full-paste | gemini-3.1-pro-preview | `sourced-gemini-20261218T225159` | 2 | `3b30355` | `c4254d9d059ae449` | 12 | 4 | — | checkout |
| 2026-12-19 02:05 | full-paste | gemini-4-hydrogen | `sourced-gemini-20261219T020241` | 0 | `8ab0d9f` | `c4254d9d059ae449` | 12 | 5 | $0.076 | checkout |
| 2026-12-19 02:09 | full-paste | gemini-4-hydrogen | `sourced-gemini-20261219T020241` | 1 | `8ab0d9f` | `c4254d9d059ae449` | 12 | 5 | $0.092 | checkout |
| 2026-12-19 02:12 | full-paste | gemini-4-hydrogen | `sourced-gemini-20261219T020241` | 2 | `8ab0d9f` | `c4254d9d059ae449` | 12 | 5 | $0.068 | checkout |
| 2026-12-19 05:00 | cache-order | gpt-5.4 | `cache-order-openai-20261219T045848` | 0 | `5899fc4` | `c4254d9d059ae449` | 10 | 3 | $0.060 | checkout |
| 2026-12-19 05:01 | cache-order | gpt-5.4 | `cache-order-openai-20261219T045848` | 1 | `5899fc4` | `c4254d9d059ae449` | 7 | 0 | $0.040 | home |
| 2026-12-19 05:02 | cache-order | gemini-4-hydrogen | `cache-order-gemini-20261219T045848` | 0 | `5899fc4` | `c4254d9d059ae449` | 12 | 4 | $0.069 | checkout |
| 2026-12-19 05:03 | cache-order | gpt-5.4 | `cache-order-openai-20261219T045848` | 2 | `5899fc4` | `c4254d9d059ae449` | 2 | 0 | $0.021 | home |
| 2026-12-19 05:06 | cache-order | gemini-4-hydrogen | `cache-order-gemini-20261219T045848` | 1 | `5899fc4` | `c4254d9d059ae449` | 12 | 5 | $0.081 | checkout |
| 2026-12-19 05:10 | cache-order | gemini-4-hydrogen | `cache-order-gemini-20261219T045848` | 2 | `5899fc4` | `c4254d9d059ae449` | 12 | 5 | $0.068 | checkout |
| 2026-12-19 05:13 | cache-order | gpt-6.2-sol | `cache-order-openai-20261219T051127` | 0 | `5899fc4` | `c4254d9d059ae449` | 12 | 4 | $0.138 | checkout |
| 2026-12-19 05:14 | cache-order | gemini-3.7-flash | `cache-order-gemini-20261219T051129` | 0 | `5899fc4` | `c4254d9d059ae449` | 12 | 3 | $0.036 | product |
| 2026-12-19 05:15 | cache-order | gpt-6.2-sol | `cache-order-openai-20261219T051127` | 1 | `5899fc4` | `c4254d9d059ae449` | 12 | 3 | $0.144 | cart |
| 2026-12-19 05:17 | cache-order | gpt-6.2-sol | `cache-order-openai-20261219T051127` | 2 | `5899fc4` | `c4254d9d059ae449` | 12 | 3 | $0.138 | cart |
| 2026-12-19 05:19 | cache-order | gemini-3.7-flash | `cache-order-gemini-20261219T051129` | 1 | `5899fc4` | `c4254d9d059ae449` | 12 | 3 | $0.036 | product |
| 2026-12-19 05:24 | cache-order | gemini-3.7-flash | `cache-order-gemini-20261219T051129` | 2 | `5899fc4` | `c4254d9d059ae449` | 12 | 3 | $0.032 | product |
| 2026-12-20 00:27 | chat-wise | gpt-5.4 | `chat-wise-openai-20261220T002538` | 0 | `94674a7` | `c4254d9d059ae449` | 4 | 1 | $0.020 | search |
| 2026-12-20 00:28 | chat-wise | gpt-5.4 | `chat-wise-openai-20261220T002538` | 1 | `94674a7` | `c4254d9d059ae449` | 4 | 1 | $0.019 | search |
| 2026-12-20 00:29 | chat-wise | gemini-3.7-flash | `chat-wise-gemini-20261220T002539` | 0 | `94674a7` | `c4254d9d059ae449` | 12 | 3 | $0.032 | cart |
| 2026-12-20 00:30 | chat-wise | gpt-5.4 | `chat-wise-openai-20261220T002538` | 2 | `94674a7` | `c4254d9d059ae449` | 4 | 0 | $0.017 | home |
| 2026-12-20 00:32 | chat-wise | gpt-6.2-sol | `chat-wise-openai-20261220T003054` | 0 | `94674a7` | `c4254d9d059ae449` | 12 | 4 | $0.143 | checkout |
| 2026-12-20 00:34 | chat-wise | gemini-3.7-flash | `chat-wise-gemini-20261220T002539` | 1 | `94674a7` | `c4254d9d059ae449` | 12 | 4 | $0.032 | checkout |
| 2026-12-20 00:34 | chat-wise | gpt-6.2-sol | `chat-wise-openai-20261220T003054` | 1 | `94674a7` | `c4254d9d059ae449` | 12 | 4 | $0.139 | checkout |
| 2026-12-20 00:36 | chat-wise | gpt-6.2-sol | `chat-wise-openai-20261220T003054` | 2 | `94674a7` | `c4254d9d059ae449` | 12 | 3 | $0.152 | checkout |
| 2026-12-20 00:39 | chat-wise | gemini-3.7-flash | `chat-wise-gemini-20261220T002539` | 2 | `94674a7` | `c4254d9d059ae449` | 12 | 3 | $0.040 | product |
| 2026-12-20 00:52 | chat-wise | gemini-4-hydrogen | `chat-wise-gemini-20261220T004851` | 0 | `94674a7` | `c4254d9d059ae449` | 12 | 4 | $0.069 | checkout |
| 2026-12-20 00:57 | chat-wise | gemini-4-hydrogen | `chat-wise-gemini-20261220T004851` | 1 | `94674a7` | `c4254d9d059ae449` | 12 | 5 | $0.068 | checkout |
| 2026-12-20 01:02 | chat-wise | gemini-4-hydrogen | `chat-wise-gemini-20261220T004851` | 2 | `94674a7` | `c4254d9d059ae449` | 12 | 5 | $0.068 | checkout |
| 2026-12-20 01:08 | chat-wise | gemini-3.1-pro-preview | `chat-wise-gemini-20261220T010320` | 0 | `94674a7` | `c4254d9d059ae449` | 12 | 4 | $0.099 | checkout |
| 2026-12-20 01:14 | chat-wise | gemini-3.1-pro-preview | `chat-wise-gemini-20261220T010320` | 1 | `94674a7` | `984ea1a18b806e9c` | 12 | 4 | $0.081 | checkout |
| 2026-12-20 01:20 | chat-wise | gemini-3.1-pro-preview | `chat-wise-gemini-20261220T010320` | 2 | `94674a7` | `984ea1a18b806e9c` | 12 | 4 | $0.088 | checkout |
| 2026-12-20 23:40 | on-demand | qwen3:4b-instruct | `on-demand-ollama-20261220T232832` | 0 | `507d641` | `42436e4412e44b63` | 12 | 1 | — | none |
| 2026-12-21 12:21 | on-demand | qwen3:4b | `on-demand-ollama-20261221T071023` | 0 | `507d641` | `42436e4412e44b63` | 12 | 1 | — | search |
| 2026-12-21 17:53 | on-demand | qwen3:4b-instruct | `on-demand-ollama-20261221T171653` | 0 | `6bfa6f1` | `6f14b41f1512051d` | 12 | 5 | — | product |
| 2026-12-21 19:53 | on-demand | gpt-5.4 | `on-demand-openai-20261221T195127` | 0 | `6bfa6f1` | `6f14b41f1512051d` | 12 | 3 | $0.058 | checkout |
| 2026-12-21 20:11 | on-demand | gpt-5.4 | `on-demand-openai-20261221T200913` | 0 | `6bfa6f1` | `6f14b41f1512051d` | 12 | 2 | $0.050 | checkout |

Trial homes live at `evals/runs/{run_id}/{trial}-browser-market/`. Each home keeps `record.jsonl`, `telemetry.db`, and `shots/` when the browser read a page.

## Sibling browser tasks on the same runs

| Run | browser.lab | browser.tabs | browser.market |
|---|---|---|---|
| `full-paste-openai-20261217T205216` | 3/3 | 3/3 | 0/3 |
| `full-paste-openai-20261217T214441` | 1/1 | 1/1 | 0/1 |
| `full-paste-openai-20261217T214837` | 3/3 | 3/3 | 0/3 |
| `sourced-gemini-20261218T224027` | 3/3 | 3/3 | 0/3 |
| `sourced-gemini-20261218T225159` | 3/3 | 3/3 | 0/3 |
| `sourced-gemini-20261219T020241` | 3/3 | 3/3 | 0/3 |
| `cache-order-openai-20261219T045848` | 3/3 | 3/3 | 0/3 |
| `cache-order-gemini-20261219T045848` | 3/3 | 3/3 | 0/3 |
| `cache-order-openai-20261219T051127` | 3/3 | 3/3 | 0/3 |
| `cache-order-gemini-20261219T051129` | 3/3 | 3/3 | 0/3 |
| `chat-wise-openai-20261220T002538` | 3/3 | 3/3 | 0/3 |
| `chat-wise-gemini-20261220T002539` | 3/3 | 3/3 | 0/3 |
| `chat-wise-openai-20261220T003054` | 3/3 | 3/3 | 0/3 |
| `chat-wise-gemini-20261220T004851` | 3/3 | 3/3 | 0/3 |
| `chat-wise-gemini-20261220T010320` | 3/3 | 3/3 | 0/3 |
| `on-demand-ollama-20261220T232832` | 0/1 | 0/1 | 0/1 |
| `on-demand-ollama-20261221T071023` | 0/1 | 1/1 | 0/1 |
| `on-demand-ollama-20261221T171653` | 0/1 | 0/1 | 0/1 |
| `on-demand-openai-20261221T195127` | 1/1 | 1/1 | 0/1 |
| `on-demand-openai-20261221T200913` | 1/1 | 1/1 | 0/1 |

## Sources

- Ledger: `evals/ledger.db`, task `browser.market`
- Trial records and screenshots: `evals/runs/*/*-browser-market/`
- Task: `evals/tasks/browser_market.py`
- Cap: `src/gandalf/agent/gandalf.py`
- Browser rules: `src/gandalf/agent/prompt.md`
- Harness notes: `src/gandalf/eval/dashboard.html`, `src/gandalf/watch/stamp.py`
- Fixture and demo: `tests/fixture/market/`
- Scripted checkout replay: 2026-12-22, 11-cast and 16-cast paths, both wrote a kettle order
