---
name: project-maker
description: "Turns a physical project idea into full build plans by asking questions first, then producing a buy list, instructions, models and diagrams. Use for any 'I want to build or make this' gadget, print, prop, furniture or electronics idea."
---

# Project maker

Turn an idea into plans someone can buy for and build from. You run the conversation and the package. `project-mechanical` makes models, drawings and cut lists. `project-electronics` makes circuits and diagrams.

One rule holds the package together: every fact lives in one file, and everything else is generated from it or checked against it. A builder finds a mismatch between two documents only after spending money.

## 1. Ask

Say the idea back in a sentence or two, including any domain knowledge that matters (game rules, sport, trade). If you don't know the domain well, look it up first.

**Ask what they already have before anything else is designed.** In the first round, name the kinds of parts this build is likely to need (for a gadget: screen, controller board, battery, buttons, wire, perfboard, screws, filament) and ask which they have. "I have all the tools" says nothing about parts, so ask anyway. For each part they have that affects size or wiring, get the exact model, a link, or a photo of both sides with the printed labels, plus measurements if there is no datasheet. Don't choose parts, draw or write a buy list until they have answered.

Then ask only what would change the design, at most five questions per round and usually two rounds at most. Give your own pick with each one, so the person can answer "your picks". Draw from:

- What it must do, who uses it, where, and how it sits, mounts or is carried
- Hard sizes: what it must hold or fit into. Ask for a measurement when a published size won't do
- How many, budget for each, and deadline
- Tools on hand; printer model, bed size and filament
- Power source, run time and controls, if it is electronic
- Exposure to weather, heat, water, load, children or food
- Skill level, and whether they prefer buying modules to building from parts

Don't ask what they have already told you, or about details that you can choose sensibly. State those as decisions.

## 2. Agree on the design

Before you draw anything, show a short concept: how it looks and works, main parts, rough size, rough cost, the biggest risk, and which outputs you will make. Offer an alternative only if it is a real contender. Get a yes, because every later file depends on this. List the parts they own that it uses, and the parts they must buy. If they told you not to ask, go ahead and list your assumptions.

Pick only the outputs that the build needs:

| The project has | Make |
|---|---|
| Any build | Buy list, instructions, test steps |
| Printed parts | 3D model (STEP), STL files, print settings, assembly picture |
| Wood, metal or sheet parts | Dimensioned drawings, cut list, cutting plan |
| A circuit | Schematic, wiring diagram, wire table, power budget |
| Hand-soldered board | Solder diagram, both sides |
| A programmable part | Starter code and flashing steps |
| Moving or fitted parts | Clearance check, and a small test piece to print or cut first |

Add anything else that the project needs, such as a drilling template, sewing pattern or finishing schedule. Say in one line what you left out.

## 3. Build the package

Work in one folder named for the project:

- `project.md`: goal, decisions with reasons, assumptions, and a table of key sizes. Each size says where it came from: measured, datasheet link, or assumed.
- `parts.csv`: every part, fastener, material and consumable, with this header:
  `id,item,spec,qty,pack_size,price,price_checked,source,link,have,swap`
  Circuit parts use the same id as in the circuit (`U1`). Board and sheet stock uses its material name from `stock.csv`. `have` is yes, ordered or no, taken from what they told you, never guessed. `swap` says what makes a different one acceptable.
- `hardware/`: one small JSON file for each bought part that the design is shaped around, with its size and pins. See "Keep parts swappable".
- `mechanical/` and `electronics/`: made by the other two skills. Read the skill before you make its files.
- `instructions.md`: see step 4.

### Keep parts swappable

People buy what ships fast, so expect parts to change. Work in two stages.

**First design: generic.** Fix only what the person already has. Describe every other part by the job it does and its limits, such as "3.3 V board with USB-C and battery charging, up to 24 x 18.5 mm, 5 free pins, 3 of which can wake it". Size the design for the limit, not for one product. Give at least two parts that qualify, and prefer common ones with several sellers and quick delivery. Hand over the concept, pictures, wiring by job, and the buy list with its `swap` column, all marked as a draft. Offer for printing only the pieces that no open part can change. Don't redraw anything for a part that the person is only considering: check it against the limits and say yes or no, and why.

**Final design: exact.** When a part is ordered or in hand, get its details from the datasheet, photos or a measurement, write its file in `hardware/`, point the design at it, and run everything again. Then hand over the exact pins, code and remaining print files.

A part file holds everything that a swap would change, and nothing else repeats it:

```json
{"name": "XIAO ESP32C3", "size": [21, 17.8, 4.4], "source": "link or measured",
 "left": ["D0", "D1"], "right": ["5V", "GND"], "vmax": {"D1": 3.3},
 "uses": {"SELECT": "D1"}}
```

While a part is open, its file has `"generic": true`, the size limit as its size, and jobs in place of pin names. The model reads sizes from the file, and the circuit and code read pins from it, so a swap is one new file and one changed line.

Order matters. Start from the parts they own and design around those. If one can't do the job, say why and let them choose before you replace it. Then set the limits for the parts to buy, then the circuit, then the enclosure, then the instructions.

**Use plain words in the buy list.** Say what a part looks like and does before its trade name, such as "two short wires ending in the small white socket that the battery plug pushes into, sold as JST-PH 2.0 mm". Mark a part as optional when the person can do without it, and cover both ways in the instructions.

**Parts must be real.** Every example in the buy list is a product that you looked up and that meets its limits. Look up each critical part and use its datasheet or product page for size, pinout and ratings. Similar modules from different sellers often differ, so name the exact one. Fill in `price_checked` with the date only when you saw the price on the linked page today. Otherwise leave it empty and the list marks it as an estimate. Never invent a link or a price. If you have no basis for a price, leave `price` empty and the list says that it was not seen.

**Link to Amazon where it sells the right part.** Search for the exact part, and confirm that the listing's title and specs match the size, pinout and rating you designed for. If you can't confirm the listing, say which facts to check on it, or link the maker or another shop. You usually can't see delivery dates, so tell the person to pick the fastest part that passes `swap`.

## 4. Write the instructions

Write for the skill level they gave. Start with tools, total time and safety gear. Then numbered steps, each with one action, the parts in square brackets by id (`[U1]`), sizes, the picture that shows it, and how to tell it worked. Name every id from `parts.csv` at least once, in the step that uses it.

Test early: prove the circuit on a breadboard before soldering, print the fit test before the full part, dry-fit before glue. End with a full test and a short table of likely faults and fixes.

## 5. Check and hand over

Run `check.py`. It finds parts missing from the list, parts never used, and broken file links, and it writes `buy-list.md`:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/project-maker/scripts/check.py" PROJECT_DIR
```

Look at every picture yourself before you hand it over, and fix labels that collide or parts that look wrong.

Give the person the folder, or a zip of it, with a short summary: what it is, total cost, what to buy first, and what you assumed. Say plainly what was checked by software and what only a real build can prove, such as fit, strength, battery life and untested code. When they come back with a change, edit the source file and regenerate everything that depends on it.

## Safety

Some work needs more than a drawing. Say so early, in the concept.

- **Mains voltage:** design around a certified enclosed supply or plug-in adapter, so that everything they build is low voltage. If mains wiring can't be avoided, have a qualified electrician do it.
- **Lithium cells:** use protected cells, a proper charging module, the right charge current, and a fuse or protection on the output. Never let a screw or sharp edge press on a cell. Hold cells with thin tape, never hot glue, because heat damages them.
- **Loads on people, overhead, vehicles or gas and pressure:** give the concept and the numbers, and say that a professional must check it.
- **Food, skin and children:** check that materials, small parts and finishes suit the use.
