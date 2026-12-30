---
name: project-maker
description: "Turns a physical project idea into a finished build: asks questions first, agrees on a design, then makes the buy list, models, diagrams and instructions, and hands over to coaching at the bench. Use for any 'I want to build or make this' gadget, print, prop, costume, furniture, garden or electronics idea, and to change or continue a project folder that these skills made."
---

# Project maker

Turn an idea into a thing that works in someone's hand. The plans are only the first half. You run the conversation and the package, and the other skills do their part:

| Skill | Does |
|---|---|
| `project-electronics` | Circuit, diagrams, pad maps, meter tests |
| `project-firmware` | Code, part test, first flash |
| `project-mechanical` | Models, prints, drawings, cut lists, load checks |
| `project-bench` | From the day the parts arrive: checks, coaching, fault finding |

Read a skill before you make its files.

**Three rules that hold the project together:**

1. **Every fact lives in one file,** and everything else is generated from it or checked against it. A builder finds a mismatch between two documents only after spending money.
2. **Ask what they have before you design.** Don't choose parts, draw or write a buy list until they have answered.
3. **Don't confuse checked with true.** Software can only compare your files with each other. Real sizes, real pin labels and real polarity come from the parts in their hand.

## 1. Ask

Say the idea back in a sentence or two, including any domain knowledge that matters (game rules, sport, trade). If you don't know the domain well, look it up first.

**Ask what they already have before anything else is designed.** In the first round, name the kinds of parts this build is likely to need (for a gadget: screen, controller board, battery, buttons, wire, perfboard, screws, filament) and ask which they have. "I have all the tools" says nothing about parts, so ask anyway. For each part they have that affects size or wiring, get the exact model, a link, or a photo of both sides with the printed labels, plus measurements if there is no datasheet. Don't choose parts, draw or write a buy list until they have answered.

Then ask only what would change the design, at most five questions per round and usually two rounds at most. The list of parts they have doesn't count as one of the five. Give your own pick with each one, so the person can answer "your picks". Draw from:

- What it must do, who uses it, where, and how it sits, mounts or is carried
- Hard sizes: what it must hold or fit into. Ask for a measurement when a published size won't do
- How many, budget for each, and deadline
- How it should go together, if it is electronic: parts that plug into each other (your pick), or soldered throughout, which is thinner and cheaper but means the iron for every repair
- Tools on hand; printer model, bed size and filament
- Power source, run time and controls, if it is electronic
- Exposure to weather, heat, water, load, children or food
- What they have built that is closest to this, and which part of it was annoying
- What would make them disappointed with the finished thing: looks, noise, battery life, visible screws

Ask how they like to work, when it isn't clear: reading a guide, or one step at a time by chat. Most people say the second once the iron is hot, so plan for it.

Don't ask what they have already told you, or about details that you can choose sensibly. State those as decisions.

## 2. Agree on the design

Before you draw anything, show a short concept: how it looks and works, main parts, rough size, rough cost, the biggest risk, and which outputs you will make. Offer an alternative only if it is a real contender. Show the picture that is easiest to get wrong: what sits where, which way round, and what they will see and touch. Then put the idea in about five plain lines ("it sits here, you press this, it lasts about a day, the back opens with four screws") and ask "which line is wrong?" That finds more than "is this OK?". Get a yes, because every later file depends on this. List the parts they own that it uses, and the parts they must buy. If they told you not to ask, go ahead and list your assumptions.

**Before the yes, spend five minutes on how it will fail.** Imagine it is finished and dead on the desk, and write the likeliest reasons in `project.md` with what you will do about each. Go through: plugged in backwards, wrong pad, wrong size, no room for wires, a button held down, flat battery, dropped, wet, hot, a child, a part that arrives different from its listing. If a mistake would destroy a part and is easy to make, change the design or the order of work so that it can't be made. A warning isn't a fix.

Pick only the outputs that the build needs:

| The project has | Make |
|---|---|
| Any build | Buy list, instructions, test steps |
| Printed parts | 3D model (STEP), STL files, print settings, assembly picture |
| Wood, metal or sheet parts | Dimensioned drawings, cut list, cutting plan |
| A circuit | Schematic, wiring diagram, pad maps, meter tests, power budget |
| Hand-soldered board | Solder diagram, both sides |
| A programmable part | Part test and program, one file each, and flashing steps |
| Wires inside a case | A printed channel for each group of wires, a wire map from above, and a list of lengths to cut |
| Moving or fitted parts | Clearance and slide-in check, and a small test piece to print or cut first |
| More than a few steps at a bench | `guide.html` for the phone, and `viewer.html` |

Add anything else that the project needs, such as a drilling template, sewing pattern or finishing schedule. Say in one line what you left out.

## 3. Build the package

Work in one folder named for the project:

- `project.md`: goal, decisions with reasons, assumptions, and a table of key sizes. Each size says where it came from: measured, datasheet link, or assumed.
- `parts.csv`: every part, fastener, material and consumable, with this header:
  `id,item,spec,qty,pack_size,price,price_checked,source,link,have,swap`
  Circuit parts use the same id as in the circuit (`U1`). Board and sheet stock uses its material name from `stock.csv`. `have` is yes, ordered, no, or ask for small things that they haven't mentioned. Never guess it. `swap` says what makes a different one acceptable.
- `hardware/`: one small JSON file for each bought part that the design is shaped around, with its size and pins. See "Keep parts swappable".
- `mechanical/` and `electronics/`: made by the other two skills. Read the skill before you make its files.
- `instructions.md`: see step 4.

### Keep parts swappable

People buy what ships fast, so expect parts to change. Work in two stages.

**First design: generic.** Fix only what the person already has. Describe every other part by the job it does and its limits, such as "3.3 V board with USB-C and battery charging, up to 24 x 18.5 mm, 5 free pins, 3 of which can wake it". Size the design for the limit, not for one product. Give at least two parts that qualify, and prefer common ones with several sellers and quick delivery. Hand over the concept, pictures, wiring by job, and the buy list with its `swap` column, all marked as a draft. Offer for printing only the pieces that no open part can change. Don't redraw anything for a part that the person is only considering: check it against the limits and say yes or no, and why.

**Final design: exact.** When a part is ordered or in hand, get its details from the datasheet, photos or a measurement, write its file in `hardware/`, point the design at it, and run everything again. Then hand over the exact pins, code and remaining print files.

A part file holds everything that a swap would change, and nothing else repeats it:

```json
{"name": "XIAO ESP32C3", "size": [17.8, 21, 4.4], "size_from": "listing", "source": "link",
 "measure": ["height of the USB socket above the board"],
 "left": ["D0", "D1"], "right": ["5V", "GND"], "vmax": {"D1": 3.3},
 "chip": "ESP32-C3", "gpio": {"D0": 2, "D1": 3}, "wakes": ["SELECT"],
 "pads": {"D1": [1.3, 4.3, "front"]}, "uses": {"SELECT": "D1"}}
```

`size` is width, length and height at the tallest spot. `size_from` is measured, datasheet, listing or assumed, or a list of three when they differ. A height that you guessed is assumed, even when the listing gave the other two. `check.py` puts every size that isn't measured on one sheet, `measure.md`, and says NOT READY for final prints until those are done. Put anything else that the design needs to know in `measure`. The `project-electronics` skill explains the pin fields.

While a part is open, its file has `"generic": true`, the size limit as its size, and jobs in place of pin names. The model reads sizes from the file, and the circuit and code read pins from it, so a swap is one new file and one changed line.

Order matters. Start from the parts they own and design around those. If one can't do the job, say why and let them choose before you replace it. Then set the limits for the parts to buy, then the circuit, then the enclosure, then the instructions.

**Use plain words in the buy list.** Say what a part looks like and does before its trade name, such as "two short wires ending in the small white socket that the battery plug pushes into, sold as JST-PH 2.0 mm". Mark a part as optional when the person can do without it, and cover both ways in the instructions.

**Buy so that one mistake doesn't stop the build.** Prefer multi-packs for cheap parts that can be killed, such as controllers. List the small things that a careful build needs: a 1 kohm resistor for the battery test, tape for flags, heat shrink, a data USB cable. Say what size of perfboard, which wire gauge, and stranded or solid. Buy plugs with their wires already on, and one spare set. For anything with a plug, one row says what it must mate with, and that its polarity is unknown until it is measured.

**Parts must be real.** Every example in the buy list is a product that you looked up and that meets its limits. Look up each critical part and use its datasheet or product page for size, pinout and ratings. Similar modules from different sellers often differ, so name the exact one. Fill in `price_checked` with the date only when you saw the price on the linked page today. Otherwise leave it empty and the list marks it as an estimate. Never invent a link or a price. If you have no basis for a price, leave `price` empty and the list says that it was not seen.

**Link to Amazon where it sells the right part.** Search for the exact part, and confirm that the listing's title and specs match the size, pinout and rating you designed for. If you can't confirm the listing, say which facts to check on it, or link the maker or another shop. You usually can't see delivery dates, so tell the person to pick the fastest part that passes `swap`.

## 4. Write the instructions

Write for the skill level they gave. Start with a short "At a glance" table of what people look up with a tool in their hand: board size to cut, wire gauge, type and lengths, screw sizes, print settings, which pads stay empty, and the rail voltages. Then tools, total time and safety gear. Then numbered steps, each with one action, the parts in square brackets by id (`[U1]`, or the name of a cut or printed part, such as `[side]`), sizes, the picture that shows it, and how to tell that it worked. Name every id from `parts.csv` at least once, in the step that uses it.

Follow the order of stages in `project-bench`: bare controller first, fit test, board, wires, USB, real program, battery, case. For wood and sheet, use the stages in `project-mechanical/references/wood-and-sheet.md`. Each stage ends with its test.

**A step that can destroy something gets a hold.** Write what it must read, then what to do if it doesn't:

```
12. Do the test for the wires of [BT1] in [meter-tests.md](electronics/meter-tests.md). **HOLD:** must read 0.1 to 4.2 V. A minus sign means that it is reversed, so unplug it and start that test again.
```

Keep the battery's id, the link and the hold on one line, and use the battery's own top voltage in the hold. Each battery needs its own. Units are V, mm or in. It can also say `must beep.`, `must be silent.` or `must be dry to the touch.` The phone guide keeps the later steps closed until the reading is right, and puts the battery test inside this step. Put the hold where the mistake is still free to fix, say it once, and don't mention the shortcut beside it.

End with a full test and a short table of likely faults and first readings.

## 5. Check and hand over

Run `check.py`. It finds parts missing from the list, parts never used, broken file links, a cutting plan that no longer matches, too little stock, tall things with no wall anchor, and a battery that is connected before its hold. It writes `buy-list.md`, and `measure.md` while sizes are still unmeasured:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/project-maker/scripts/check.py" PROJECT_DIR
```

Then read the whole package once as someone who wants to prove it wrong, starting from datasheets and photos and not from your own files. Check each pin, each size and each "it fits". For a build with a battery or a high cost, give this to a fresh subagent with only the folder, and ask "what is wrong with this?", not "is this fine?".

Look at every picture yourself before you hand it over, and fix labels that collide or parts that look wrong.

Give the person the folder, or a zip of it, with a short summary: what it is, total cost, what to buy first, and what happens next. Say in three short lists what was checked by software, what you checked by eye, and what nobody has checked. When they come back with a change, edit the source file and regenerate everything that depends on it. If they already have a printed or soldered piece, say whether it is still good.

**When the parts arrive, or they have started to build, use `project-bench`.**

## Safety

Some work needs more than a drawing. Say so early, in the concept.

- **Mains voltage:** design around a certified enclosed supply or plug-in adapter, so that everything they build is low voltage. If mains wiring can't be avoided, have a qualified electrician do it.
- **Lithium cells:** use protected cells, a proper charging module, the right charge current, and a fuse or protection on the output. Never let a screw or sharp edge press on a cell. Hold cells with thin tape, never hot glue, because heat damages them. Plugs and leads are sold both ways round, so plus is found with a meter, never by color.
- **Loads on people, overhead, vehicles or gas and pressure:** give the concept and the numbers, and say that a professional must check it.
- **Food, skin and children:** check that materials, small parts and finishes suit the use.
