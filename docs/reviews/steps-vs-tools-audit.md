# Project steps vs. tool lists — full catalogue audit

Date: 2026-11-30. Scope: all 63 fixtures in `contract/fixtures/`. Read-only; no fixture was changed.

**Question asked of every project:** could a beginner finish this build using only what the steps say and
what the materials list (the cart) contains?

**Method.** Seven read-only auditors each took 9 fixtures in alphabetical order. Each read the summary,
difficulty, steps and every `materials` line (`qty`, `category: tool|material`) and checked the cut lists
against the stock bought, allowing for real lumber sizes (a 1x board is 3/4 in thick, a 1x6 is 5 1/2 in
wide, a 2x2 is 1 1/2 in square) and roughly 1/8 in lost to each saw cut. Findings had to quote the step.
Calibration example given to every auditor: the Floating Wall Shelf problems that started this audit.

**Spot checks.** Nine of the more surprising claims were re-checked against the fixture files: cedar
planter boxes stock, plywood bookcase edge banding, magnetic spice rack discs, platform bed rail
fasteners, garden storage bench and kids chalk table having no measurements, tomato cage mesh, end-grain
board glue step, steel pipe bookshelf assembly order. All nine held. Some findings are judgment rather
than arithmetic (whether a named tool is big enough, whether a step "needs" a router); confirm those when
fixing.

**Categories.** `UNLISTED_TOOL` a step uses, or standard technique needs, a tool not in the list ·
`MISSING_DIM` a size, length, spacing or count the builder needs is never given · `UNDERSPECIFIED` the
step skips technique · `UNSAFE` a hard or dangerous operation with no guide, clamp or protective gear ·
`CONTRADICTION` the steps disagree with the materials or with themselves · `MISSING_BASICS` everyday
basics absent from the list (tape measure, pencil, square, safety glasses, hearing and dust protection).

**Severity.** high = a beginner will probably fail or get hurt · medium · low.

---

## Result

| Verdict | Count |
|---|---|
| PASS | 0 |
| ISSUES — high | 30 |
| ISSUES — medium | 26 |
| ISSUES — low | 7 |

**High (30):** bat-house, brick-barbecue, cedar-gate, cedar-planter-boxes, chicken-coop-for-four,
closet-wardrobe-rack, cob-pizza-oven, concrete-kitchen-countertop, corner-workbench, dog-food-stand,
end-grain-cutting-board, floating-shelves, floating-wall-shelf, garden-storage-bench,
greenhouse-from-old-windows, kids-chalk-table, knife, pallet-wall-planter, platform-bed-frame,
plyometric-jump-box, potting-bench, rolling-welding-cart, shoe-shelf, soil-moisture-monitor, squat-rack,
steel-pipe-bookshelf, tomato-cages, welded-fire-pit-ring, wine-rack-wall-unit, workbench-with-front-vise.

**Medium (26):** adirondack-chair, canvas-and-leather-tote, cedar-raised-garden-bed, chair,
concrete-planter-trio, concrete-side-table, edison-pendant-lamp, flagstone-garden-path,
floating-nightstand, forged-bottle-opener, garage-pegboard-wall, hand-forged-wall-hooks,
hand-stitched-leather-wallet, headboard-with-reading-lights, kids-step-stool, live-edge-coffee-table,
magnetic-spice-rack, pegboard-tool-rack, pipe-desk-lamp, plywood-bookcase,
rain-barrel-collection-system, rocket-stove, shoe-rack-bench, solar-shed-lighting-kit, steel-plant-stand,
weight-plate-tree.

**Low (7):** birdhouse-kit-for-two, compost-bin-with-lid, doorway-pull-up-bar-rig, leather-tool-roll,
parallettes-pair, sandbag-training-set, steel-coat-rack.

## Patterns across the catalogue

1. **Outline-only projects (~10) need a rewrite, not a patch.** 4–6 one-line steps, no measurements,
   often no saw listed: garden-storage-bench, kids-chalk-table, closet-wardrobe-rack, corner-workbench,
   dog-food-stand, cedar-gate, potting-bench, shoe-shelf, floating-shelves, and partly chair.
2. **Steps that cannot work as written:** floating-shelves (cleat pairs glued into a V), end-grain-cutting-board
   (strips never turned 90°), steel-pipe-bookshelf (assembly order impossible), rolling-welding-cart (casters
   on a frame 6 in off the floor; no room for the bottle), tomato-cages (2 cages from the mesh, not 6; "5 ft
   circle"), weight-plate-tree (plates collide), wine-rack-wall-unit (no back to mount the cleat),
   magnetic-spice-rack ("three discs" for 12 jars), plyometric-jump-box (panel sizes ignore plywood thickness).
3. **Stock doesn't cover the cut list,** usually because it only fits with zero-width saw cuts:
   cedar-planter-boxes, headboard-with-reading-lights, steel-pipe-bookshelf, floating-wall-shelf,
   squat-rack, cedar-raised-garden-bed, potting-bench, wine-rack-wall-unit; short outright:
   plywood-bookcase banding, platform-bed-frame fasteners, greenhouse roof panels, cob-pizza-oven gravel,
   cedar-gate concrete, chicken-coop hinges and washers.
4. **Safety:** load-bearing builds with no rating or load test (squat-rack, weight-plate-tree,
   pallet-wall-planter); welding zinc-plated chain (rolling-welding-cart); oil quench without lid, shield or
   extinguisher (knife); unguided circular-saw bevel rips on narrow strips (floating-wall-shelf,
   floating-shelves, garage-pegboard-wall); 4x4 cuts with a 7 1/4 in saw that only cuts ~2 3/8 in deep
   (chicken-coop, platform-bed, greenhouse, workbench).
5. **Everyday tools missing almost everywhere:** tape measure and pencil in nearly every project; the
   brush, sandpaper or rags a finishing step uses in about half; stud finder, level and drill bits often.

## Recommended fix order

1. A shared shop-basics kit (tape measure, pencil, square, safety glasses, hearing and dust protection,
   sandpaper, brushes, rags) added once, using the existing `ownedDefault` field, so it shows without
   inflating the cart. Closes pattern 5 everywhere.
2. High severity: the outline-only rewrites and the "cannot work" list first.
3. Medium and low: mostly measurement and quantity fixes; each finding below carries a concrete fix.
4. Longer term: structured step data (parts, sizes) would let CI check cut lists against stock (pattern 3)
   and is the same change per-step build drawings need.

---

## Findings by project

Format: `[CATEGORY] step N: "quote" → problem → fix`.

### adirondack-chair — medium
- [UNLISTED_TOOL] step 4: "Bolt the front legs to the outside of the stringers with the carriage bolts" → needs a 1/4 in bit and a 7/16 in wrench; only a #8 countersink is listed → add a 1/4 in brad-point bit and a 7/16 in wrench.
- [UNLISTED_TOOL] step 8: "brush on two coats of timber oil" → no brush or rag → add a 2 in brush and lint-free rags.
- [UNDERSPECIFIED] step 5: "with 1/4 in spacers between them" → spacers not listed; step 6 string compass needs string and a nail → say "two 1/4 in plywood scraps" and "a nail, 30 in of string and a pencil".
- [UNDERSPECIFIED] step 1: parts assigned to stock only loosely; front legs, apron, back supports and arm braces never assigned → add a cut list mapping each part to a board.
- [UNSAFE] step 6: "cut it in place with the jigsaw" → cutting slat tops on the assembled chair near screws → mark in place, remove the slats, clamp and cut on the bench.
- MISSING_BASICS: pencil, hearing protection, dust mask.

### bat-house — high
- [UNSAFE] step 8: "Mount it 12 ft or higher, ideally 15 to 20 ft" → driving screws at height holding the box; no ladder or warning → add a 20 ft extension ladder, a second person, pre-drill on the ground.
- [UNSAFE][UNLISTED_TOOL] step 1: "Cut three 24 in wide pieces from the plywood" → ripping a 4x4 ft sheet freehand → add a 50 in clamp-on straightedge and sawhorses, or have the store rip it.
- [UNDERSPECIFIED] step 2: "Saw shallow grooves… 1/32 in to 1/16 in deep" → no saw or depth method; ~50–100 grooves → set circular saw depth to 1/16 in, clamp, run against the straightedge every 1/2 in.
- [UNDERSPECIFIED] step 6: "Screw the roof on flush with the back" → 1 in screws give 1/4 in bite; no pilot bits → use 1 5/8 in exterior screws and a 1/8 in pilot bit.
- [UNLISTED_TOOL] step 8: "into the wall framing" → no stud finder → add one, or masonry anchors for brick.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection.

### birdhouse-kit-for-two — low
- [UNDERSPECIFIED] step 5: clean-out door side is 8 1/2 in, same as the front, so it binds on the roof; step 6 doesn't warn against nailing into the door → cut the door side 8 1/4 in; nail the roof only into front, back and fixed side.
- [UNDERSPECIFIED] step 4: "Glue and nail the back to one side" → nails near cedar ends split → pre-drill with a 1/16 in bit.
- Arithmetic OK: 94 in of parts from a 96 in board; 4 in floor fits between the sides.
- MISSING_BASICS: pencil.

### brick-barbecue — high
- [MISSING_DIM] steps 3–4: "Dry-lay the first course in a U… plus a centre divider" → no wall lengths, bay width, height or wall thickness; the 25 x 16 in grate needs an exact bay → give a plan (single-wythe; back 56 in, sides 30 in, bays 25 1/2 in inside, 16 courses + cap). 300 bricks only works single-wythe.
- [CONTRADICTION] step 5: corbels "into the inner face of each side wall" → with a divider, one grate edge is unsupported → corbels on the side wall and the facing side of the divider.
- [CONTRADICTION] step 6: "Line the floor and back of the fire chamber with firebrick" → no masonry floor at grate height; back lining must go up with the courses → line the back from 26–40 in as you lay, move into step 4.
- [UNLISTED_TOOL] step 1: forms, stakes, gravel, rebar → no saw, hammer/nails, tamper, rebar cutter or pliers → add them.
- [UNLISTED_TOOL] step 2: "screed it level… and float it" → no screed board or float → add a third 2x4 and a magnesium float.
- [MISSING_DIM] step 1: slab thickness only implied; 2x4 forms are 3 1/2 in tall → state a 4 in slab, form tops at finished height, side lengths.
- [UNSAFE] steps 2/4: 18 bags of concrete and mortar, dry-cutting brick → no dust mask, no sealed goggles → add N95 and splash goggles.
- MISSING_BASICS: tape measure, pencil/chalk line, framing square, dust mask, hearing protection.

### canvas-and-leather-tote — medium
- [CONTRADICTION] step 8: "Cut four 1 1/2 in squares from the strap offcut" → strap is 1 in wide; offcut is only 6 in → backers 1 x 1 1/2 in, or buy wider strap / scrap leather.
- [UNLISTED_TOOL] step 8: cutting veg-tan strap → no knife or mat → add a utility knife and cutting mat.
- [UNDERSPECIFIED] steps 8–9: hole size not matched to rivet post; rotary punch can't reach 1 1/2 in into a 4-layer hem → punch 2.5–3 mm; add a drive punch and poly board.
- [MISSING_DIM] step 4: "Hem the pocket's top edge" → no hem depth or position → double-fold 1/2 + 1/2 in, centre between side seams.
- MISSING_BASICS: none.

### cedar-gate — high
- [MISSING_DIM] step 1: "Cut the two rails and three uprights" → no gate size or part lengths → e.g. rails 36 in, uprights 45 in, brace ~57 in at ~51°.
- [CONTRADICTION] steps 1–2: four 1x4x6 boards can't yield rails, uprights over 36 in and a brace → list 5–6 boards or lengths that fit 4.
- [UNLISTED_TOOL] steps 1/4: drill is the only tool → add circular saw, speed square, clamps, post level, post-hole digger, shovel.
- [CONTRADICTION] step 4: one 50 lb bag can't set two posts → 4 bags.
- [MISSING_DIM] step 4: no post length, hole size, post spacing or cure time → holes 10 in x 24–30 in, posts 37 in apart inside, wait 4 h.
- [CONTRADICTION] step 5: drop rod "so the latch is not the only keeper" → no latch listed → add a gravity latch.
- [CONTRADICTION] step 3: 2 in screws through 1 1/2 in of stacked 1x4 poke through; joint type not given → 1 1/4 in screws, 3 per joint.
- [UNLISTED_TOOL] step 6: sand and seal → no sandpaper or brush → add them.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection.

### cedar-planter-boxes — high
- [CONTRADICTION] step 1: "Cut twelve 24 in lengths" from three 6 ft boards → each board's third piece comes out short after saw cuts → buy 5 x 1x6x6 or 4 x 1x6x8.
- [CONTRADICTION] steps 1/3: 24 in corner blocks on a box one 1x6 (5 1/2 in) tall → give box height (e.g. 4 courses, 22 in), recompute boards, cut corner blocks from 2x2 to height.
- [CONTRADICTION] steps 2/4: base and blocking strips are used but never cut or listed → add a base and 1x2 blocking, and list the stock.
- [MISSING_DIM] step 3: four butted 24 in sides make 24 x 25 1/2 in, not square → two sides per course at 24 in, two at 22 1/2 in.
- [UNLISTED_TOOL] steps 1/2/5/6: drill is the only tool → add a saw, 1/4 in bit, sandpaper, brush, clamps.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection.

### cedar-raised-garden-bed — medium
- [CONTRADICTION] step 2: a 72 in picket can't yield 72 in once the dog-ear is cut; the 24 in pieces also run short → split long sides 70 + 26 in and buy 16 pickets.
- [CONTRADICTION] step 7: "fill it with a mix of topsoil and compost" → none listed; ~44 cu ft needed → add ~1.6 cu yd of bed mix.
- [UNLISTED_TOOL] steps 1/7: clear, level, check level → no shovel, rake or level → add them.
- [UNDERSPECIFIED] step 4: thin cedar ends split without pilots; no bit listed → pre-drill 1/8 in, 3/4 in from the end.
- [UNSAFE] step 2: crosscutting thin pickets and short 2x2s → no guide, sawhorses or clamps → add a speed square, sawhorses, clamps.
- MISSING_BASICS: tape measure, pencil, speed square, safety glasses, hearing protection.

### chair — medium
- [MISSING_DIM] step 1: "the 1x4 boards into seat rails, a back rest and seat slats" → no lengths, counts or seat size → give a cut list.
- [CONTRADICTION] step 5: "Screw the seat slats on from below" → only 1 1/4 in pocket screws listed; can't drive up through a rail on edge → pocket-screw through slat ends, or add cleats and wood screws.
- [UNDERSPECIFIED] step 5: back rest joining method not given → pocket holes and glue.
- [UNLISTED_TOOL] step 6: polyurethane → no brush → add one.
- MISSING_BASICS: pencil, square, hearing protection.

### chicken-coop-for-four — high
- [UNDERSPECIFIED] step 2: "Cut the two 4x4 posts into four 48 in legs" → 7 1/4 in saw cuts ~2 3/8 in deep → mark all faces, cut, rotate, cut; or list a miter saw.
- [UNDERSPECIFIED] step 2: frame screwed to legs with 2 1/2 in screws; legs never anchored → carriage bolts or 4 in structural screws; set legs on blocks or in gravel.
- [UNLISTED_TOOL] step 2: "Check it for level" → no level.
- [CONTRADICTION] steps 3/4: a 24 x 36 in door in a 36 in back wall → make it 24 x 24 in or turn it.
- [UNLISTED_TOOL] step 4: cutting openings in sheathed walls → no jigsaw → add one, or cut before sheathing.
- [UNDERSPECIFIED] step 8: roof panels with no purlins to screw into → add 2x4 purlins at 24 in.
- [MISSING_DIM] step 5: nest box height never given → tops ~14 in, below the 18 in roost.
- [MISSING_DIM] step 6: run door size not given.
- [UNDERSPECIFIED] step 4: pop door 24 in off the ground with no ramp → add a cleated ramp.
- [CONTRADICTION] step 9: 4 hinged doors need 8 hinges; 6 listed → 4 packs.
- [CONTRADICTION] step 6: fixings every 6 in need ~180–200 washers; 150 listed → 4–5 packs.
- [UNLISTED_TOOL] step 10: stain → no brush.
- MISSING_BASICS: tape measure, pencil, safety glasses, hearing protection.

### closet-wardrobe-rack — high
- [UNLISTED_TOOL] step 1: no saw listed at all.
- [MISSING_DIM] step 1: no standard or rail lengths, rod height or spacing → e.g. 72 in standards, 48 in rail, rod at 66 in.
- [UNLISTED_TOOL] step 1: no stud finder.
- [UNDERSPECIFIED] step 1: 3 in screws leave ~1 in in the stud for a loaded rail → lag screws or 4 in structural screws.
- [MISSING_DIM] step 2: rod in sockets on wall-flat standards sits ~2 in off the wall → hold it ~12 in off the wall.
- [CONTRADICTION] steps 2/4: drilled sockets vs. listed rod hangers → pick one; if sockets, list a 1 1/8 in spade bit.
- [CONTRADICTION] step 3: "Fit the lower shoe shelf" → no shelf board listed.
- [UNDERSPECIFIED] step 3: cleat face not given; 3 in screws go through a 1 1/2 in face → 3 1/2 in faces, 2 in screws.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection.

### cob-pizza-oven — high
- [CONTRADICTION] step 1: gravel base plus fill needs ~20 cu ft; 5 cu ft listed, no rubble → ~40 bags or bulk.
- [MISSING_DIM] step 1: plinth size not given; block count (36) doesn't match a 48 in ring (30) → state 48 x 48 in, 10 per course.
- [CONTRADICTION] step 2: 2x4 forms are shorter than a 4 in slab, and two 8 ft boards don't reach the perimeter → 2x6 forms, 3 boards, screws and stakes.
- [MISSING_DIM] step 2: rebar grid spacing and lengths not given → 12 in grid, 8 bars, 4 sticks.
- [UNLISTED_TOOL] step 2: no rebar cutter, pliers, wheelbarrow or tub, hoe, float or form saw → add them.
- [UNDERSPECIFIED] step 3: perlite layer has no edge → brick ring or strip form.
- [MISSING_DIM] step 5: door width not given → ~18 in.
- [UNDERSPECIFIED] step 7: "a thin plaster coat" → no recipe or thickness.
- MISSING_BASICS: tape measure, safety glasses, N95.

### compost-bin-with-lid — low
- [CONTRADICTION] step 4: panels "36 in apart" with 35 3/4 in back slats → slats don't reach → space the back posts' outside faces 35 3/4 in apart.
- [CONTRADICTION] step 2: two 35 3/4 in slats per 72 in dog-ear picket leaves no room → accept clipped corners or cut 35 in.
- [UNDERSPECIFIED] step 5: 36 in hardware cloth can't cover the base plus folds → two overlapping 40 in pieces.
- [UNDERSPECIFIED] step 7: posts stand above the top slat so the lid doesn't meet it → hinge to the post tops or add a back rail.
- MISSING_BASICS: pencil, hearing protection.

### concrete-kitchen-countertop — high
- [UNSAFE] step 3: ripping long narrow melamine strips freehand → clamp a straightedge or have the store rip them.
- [MISSING_DIM] step 3: strip width never stated → 2 1/4 in.
- [MISSING_DIM] step 2: overhang and counter size not given; 8 bags covers ~36 sq ft → state both.
- [CONTRADICTION] step 1: only 1 5/8 in drywall screws for cabinets to studs; shims not listed → add cabinet screws and shims.
- [UNLISTED_TOOL] step 3: silicone → no caulk gun.
- [UNLISTED_TOOL] step 4: foam, sanding, trimming → no knife, block or PVC cutter.
- [UNLISTED_TOOL] step 5: 10 ga mesh → no bolt cutters.
- [UNLISTED_TOOL] step 6: "running an orbital sander" → none listed.
- [UNSAFE] step 9: wet-polishing in a kitchen → GFCI outlet, eye and ear protection.
- MISSING_BASICS: pencil, square, hearing protection.

### concrete-planter-trio — medium
- [CONTRADICTION] step 4: "weigh the inner tub with gravel" → no gravel listed.
- [CONTRADICTION] steps 2/4: 1 1/2 in PVC spacer vs. 1 in fill → cut the pipe 1 in or fill 1 1/2 in.
- [UNDERSPECIFIED] step 2: nothing holds the pipe while pouring → dab of silicone.
- [UNLISTED_TOOL] step 2: no PVC cutter or hacksaw.
- [UNLISTED_TOOL] step 3: a margin trowel can't mix 160 lb → add a mortar hoe.
- [CONTRADICTION] step 6: "Cover with plastic" → no plastic listed.
- [UNLISTED_TOOL] step 7: no brush.
- MISSING_BASICS: safety glasses, tape measure, pencil.

### concrete-side-table — medium
- [CONTRADICTION] steps 3/5/6: seven 2 in foam squares (14 in) + 1 1/2 in base exceed the 15 in form → trim to 13 1/2 in or pour 1 in.
- [MISSING_DIM] step 4: wall mesh strip size not given; layout doesn't fit the roll → 12 x 13 in strips with a layout.
- [UNDERSPECIFIED] steps 4/6: no way to centre mesh in a 1 1/2 in wall → chairs or standoff tabs.
- [UNDERSPECIFIED] step 3: 1 in handhold recess leaves 1/2 in of concrete → 5/8 in deep.
- [UNLISTED_TOOL] step 4: no snips or utility knife.
- [UNSAFE] step 1: freehand melamine rips for an accurate cube → clamp a guide.
- [UNDERSPECIFIED] step 7: "pull out the foam" → it won't; cut and pry it out.
- [UNLISTED_TOOL] step 8: no brush.
- MISSING_BASICS: tape measure, pencil, square, hearing protection.

### corner-workbench — high
- [UNLISTED_TOOL] step 1: no saw.
- [MISSING_DIM] step 1: no height, leg/apron lengths, leg count or footprint → give a cut list.
- [CONTRADICTION] step 3: two 2 x 2 ft slabs "along the mitered edge" can't make an L, and no miter is cut → two 2 x 4 ft pieces with a 45° joint.
- [UNDERSPECIFIED] step 3: plywood edges can't be screwed to each other → cleat underneath.
- [UNDERSPECIFIED] step 4: vise mounting not given → lag screws, spacer, hardwood jaw liners.
- [CONTRADICTION] step 5: lower shelf and cleats not listed.
- [CONTRADICTION] step 6: gussets and sandpaper not listed.
- MISSING_BASICS: tape measure, pencil, safety glasses, hearing protection.

### dog-food-stand — high
- [MISSING_DIM] step 1: no sizes for any panel or the stand height → give a cut list.
- [CONTRADICTION] steps 1/3: 10 in circles in the sides vs. bowls on "the closed surface"; a 10 in hole drops a 10 in bowl → two 9 in holes in the top.
- [UNDERSPECIFIED] step 1: no circle layout or starter hole → string compass, 3/8 in starter hole.
- [UNDERSPECIFIED] step 2: screws into 1/2 in plywood edges split it → glue and screw through cleats; add glue.
- [CONTRADICTION] step 4: cleat stock not listed.
- [CONTRADICTION] step 5: "exterior sealer" but polyurethane listed; no brush or sandpaper.
- [UNSAFE] step 2: straight jigsaw cuts with no guide → clamp a straightedge.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection.

### doorway-pull-up-bar-rig — low
- [UNLISTED_TOOL] step 1: "confirm it with a finish nail" → no nail or hammer (hammer also seats carriage bolts).
- [MISSING_DIM] step 6: counterbore depth not given → 3/16 in.
- [UNDERSPECIFIED] step 7: no clearance hole through the ledger → 5/16 in through ledger, 3/16 in pilots; give lag spacing.
- [UNDERSPECIFIED] step 3: "sand the edges" → no sandpaper.
- MISSING_BASICS: pencil.

### edison-pendant-lamp — medium
- [MISSING_DIM] step 1: "Cut the cord to length" → no method → measure outlet to hook to hang height, plus 12 in.
- [UNDERSPECIFIED] steps 1–2: zip cord must be split ~2 in and the cloth bound before knotting and stripping.
- [UNDERSPECIFIED] step 3: neutral rib often not visible on cloth cord → check with the multimeter against the wide blade.
- [UNDERSPECIFIED] step 5: switch must break the hot conductor; position not given.
- [UNLISTED_TOOL] step 7: joist pilot hole → no stud finder, bits or ladder.
- MISSING_BASICS: tape measure, pencil, safety glasses.

### end-grain-cutting-board — high
- [CONTRADICTION] step 5: "Flip every other strip end for end… glue… the end-grain faces" → never says to rotate strips 90°; as written it glues end grain to end grain (fails) and the top stays long grain → rotate each strip 90°, glue the long-grain faces.
- [CONTRADICTION] steps 1/4: skimmed squares are no longer 1 3/4 in → cut strips to the measured width.
- [UNLISTED_TOOL] step 4: crosscut sled and cauls not listed.
- [MISSING_DIM] step 4: strip count not given → 12 strips; ~21 x 10 1/2 x 1 3/4 in board.
- [UNLISTED_TOOL] steps 2/5/6/9: no driver for the feet, scraper, glue brush or straightedge.
- MISSING_BASICS: tape measure, pencil, dust mask.

### flagstone-garden-path — medium
- [UNDERSPECIFIED] step 5: screed 1 in of sand with no rails → two 1 in pipes as rails and a 2x4.
- [UNLISTED_TOOL] steps 2/4/8/9: no line level, wheelbarrow, blower or mist nozzle.
- [CONTRADICTION] step 2: freeze areas dig 2 in deeper but quantities don't cover it → +20 bags.
- [MISSING_DIM] step 5: sand is exactly enough with zero spare → 12 bags.
- [UNSAFE] steps 6/8: a ton of stone, polymeric sand dust → gloves and N95.
- MISSING_BASICS: tape measure, work gloves, dust mask.

### floating-nightstand — medium
- [UNLISTED_TOOL] steps 2/7: no iron for edge banding, no level.
- [MISSING_DIM] step 7: wall cleat height not given; step 4 cleat position not given.
- [CONTRADICTION] step 6: #6 x 1 1/4 in screws through drawer end into the false front poke out the face → #6 x 1 in.
- [CONTRADICTION] step 6: "1/16 in gap all round" but the sizes give 1/8 in at the sides.
- [UNDERSPECIFIED] step 4: the cleat that carries the loaded case has no screw size or spacing.
- [UNDERSPECIFIED] step 6: no slide height or setback; drawer bottom size and countersink bit missing.
- MISSING_BASICS: pencil, square, hearing protection, dust mask.

### floating-shelves — high (needs a full rewrite)
- [CONTRADICTION] step 2: "Glue and screw each cleat pair into a V" → a French cleat needs the halves separate (one on the shelf, one on the wall); gluing them leaves nothing to hang on → one half under each shelf bevel down toward the wall, the other on the wall bevel up toward the wall.
- [MISSING_DIM] step 1: "Cut the nine pieces" → no lengths or rip layout → from each 8 ft board a 36 in shelf and a 36 in blank bevel-ripped at 45°.
- [UNSAFE] step 1: unguided 45° bevel rip with a circular saw → straightedge guide and clamps, or have the store cut it.
- [UNLISTED_TOOL] step 3: no stud finder.
- [UNSAFE] step 3: 2 in screws give ~3/4 in in the stud → #9 x 3 in, two per stud.
- [UNDERSPECIFIED] step 4: "hidden stop screws underneath" → never says where.
- [CONTRADICTION] materials: Danish oil is never used; no finishing step.
- [CONTRADICTION] summary: a single board with an exposed cleat doesn't look like it floats → box or front lip.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection, dust mask.

### floating-wall-shelf — high
- [UNSAFE][UNLISTED_TOOL] step 1: freehand bevel rip down the middle of a 3 1/2 in strip → bevel the cleat edge on the full panel with a straightedge guide first, or use a table saw; make halves ~3 in.
- [MISSING_DIM] step 2: front strip and end cap widths (box height) never given → e.g. 3 in.
- [MISSING_DIM] steps 1/3/4: cleat length never given; box interior is 34 1/2 in → cut halves 32 in.
- [CONTRADICTION] step 2: one 72 in board must yield two 36 in pieces plus a saw cut → buy 8 ft boards or shorten to 35 3/4 in.
- [UNDERSPECIFIED] step 3: glue-only box and glue-only load-bearing cleat; no cure time → brads or screws; cure 24 h.
- [UNLISTED_TOOL] step 3: only 6 in clamps listed for a 36 in box → two 36 in clamps.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection, dust mask.

### forged-bottle-opener — medium
- [UNLISTED_TOOL] step 1: no anvil stand, bench or vise bolts, bucket, or lighter.
- [UNSAFE] step 1: forge with no extinguisher or CO guidance → ABC extinguisher, natural-fibre clothing, CO detector.
- [UNDERSPECIFIED] steps 2/3/7: lengths given but nothing to measure or mark → steel rule, soapstone.
- MISSING_BASICS: tape measure/steel rule, soapstone.

### garage-pegboard-wall — medium
- [UNSAFE][UNLISTED_TOOL] step 5: repeated 45° bevel rips with no guide or clamps → straightedge guide and clamps.
- [MISSING_DIM] step 3: upright positions not given.
- [UNDERSPECIFIED] step 3: rail heights ambiguous; only one reading matches 43 in uprights → state exact edges.
- [UNDERSPECIFIED] step 5: cleat screws not given → #9 x 2 1/2 in, two per stud.
- [UNDERSPECIFIED] step 4: 1 1/4 in screws run into the drywall → #8 x 1 in.
- MISSING_BASICS: pencil, square, hearing protection, dust mask.

### garden-storage-bench — high
- [UNLISTED_TOOL] step 1: drill is the only tool → saw, countersink bit, sandpaper, brush.
- [MISSING_DIM] steps 1–4: no part has any size or count.
- [UNDERSPECIFIED] steps 1/2: no joint layout; 2 in screws poke through face-to-face 1x joints.
- [CONTRADICTION] step 3: storage liner not listed.
- [CONTRADICTION] step 2: 18 in piano hinge for a 30 in lid.
- [UNDERSPECIFIED] step 4: "cap the top arms" → arms never built.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection, dust mask.

### greenhouse-from-old-windows — high
- [CONTRADICTION] step 5: 6 roof panels can't cover two 10 ft slopes (10 needed) → 10–11 panels.
- [CONTRADICTION/UNDERSPECIFIED] step 5: no ridge cap, nothing closes the gable triangles, closure strips too short.
- [MISSING_DIM] steps 3/5: no wall height, pitch, rafter length, overhang or purlin spacing; birdsmouth not explained.
- [UNDERSPECIFIED] step 5: no collar ties → walls spread.
- [UNDERSPECIFIED] step 3: no sill or header blocking for windows.
- [UNSAFE] step 2: never anchored to the ground → anchors and hurricane ties.
- [UNSAFE] steps 1/6: lead test with no instruction for a positive → reject, or lead-safe wet-scraping and P100.
- [CONTRADICTION] steps 4/6: up to 7 hinges needed, 6 listed.
- [UNDERSPECIFIED] step 2: 4x4 cut depth; 3 in screws short for 4x4 corners.
- [CONTRADICTION] step 2: step places 8 blocks, 10 listed.
- [UNLISTED_TOOL] step 6: no brush.
- MISSING_BASICS: pencil, hearing protection, dust mask/respirator.

### hand-forged-wall-hooks — medium
- [UNLISTED_TOOL] step 1: nothing holds the bar for the hacksaw → vise or C-clamp.
- [MISSING_DIM] step 4: 3/4 in wide plate from 3 in of 1/4 in bar is ~0.08 in thick; no thickness or hole spacing → ~1/8 x 2 1/4 in, holes 1 1/2 in apart.
- [UNLISTED_TOOL] step 6: no drill, stud finder or level.
- [CONTRADICTION] materials: 5 gal bucket never used.
- [UNSAFE] step 1: no extinguisher or clothing guidance.
- MISSING_BASICS: ruler, soapstone.

### hand-stitched-leather-wallet — medium
- [UNLISTED_TOOL] step 3: punching on the cutting mat → poly punching board.
- [UNLISTED_TOOL] step 5: no sandpaper or burnisher/canvas.
- [CONTRADICTION] step 4: "an arm's-length piece of waxed thread" is far too short → 4x seam length (~8 ft).
- [UNDERSPECIFIED] steps 1–3: pocket edge sits outside the stitch line; pockets swallow cards → stitch inner edge or make pockets 2 1/2 in tall.
- [UNDERSPECIFIED] step 2: contact cement technique missing.
- [UNDERSPECIFIED] step 6: dry fold cracks veg-tan → dampen and crease.
- MISSING_BASICS: pencil/scratch awl, small square.

### headboard-with-reading-lights — medium
- [CONTRADICTION] step 1: twenty 32 in slats from seven 8 ft boards only with zero saw cuts → 10 boards or 31 3/4 in slats.
- [MISSING_DIM] step 4: slat run leaves 2 1/2 in unaccounted → start 1 1/4 in from each end.
- [CONTRADICTION] steps 3/6: rail holes 6 in in don't line up with the outer slats; no hole through the slat; no 3/8 in bit.
- [UNLISTED_TOOL] step 8: no level.
- [UNDERSPECIFIED] step 8: Z-clip wall screws too short → 2 1/2 in #10.
- [MISSING_DIM] step 8: mount height not given.
- [UNLISTED_TOOL] step 5: no rags or recoat time.
- MISSING_BASICS: pencil, square, hearing protection, dust mask.

### kids-chalk-table — high
- [MISSING_DIM] step 1: "Cut… to the small dimensions" → no dimensions anywhere.
- [CONTRADICTION] steps 1/3: four legs total, but each bench also screws to legs, and on two legs a bench falls over → 12 legs.
- [UNDERSPECIFIED] steps 1/2: top must be edge-glued from 1x6; no method or clamps → clamps, or a plywood top.
- [UNDERSPECIFIED] step 2: apron joint method not given.
- [UNLISTED_TOOL/UNSAFE] step 1: jigsaw is the only saw for square crosscuts in 3x3 → miter saw or circular saw.
- [UNLISTED_TOOL] steps 4/5: no roundover method, sandpaper or roller.
- [UNDERSPECIFIED] step 5: chalkboard paint recoat, cure and seasoning missing.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection, dust mask.

### kids-step-stool — medium
- [CONTRADICTION] steps 1/2: top landing is ~4 1/4 in deep but the top tread is 7 in → rip top tread ~5 in.
- [MISSING_DIM] steps 1/4: back stretcher width and height not given.
- [MISSING_DIM] step 3: hand-hole position not given.
- [UNSAFE/UNLISTED_TOOL] step 1: freehand jigsaw rips → straightedge guide.
- [UNDERSPECIFIED] step 4: treads screwed only into end grain on a child's step → glued and screwed cleats.
- MISSING_BASICS: pencil, square, hearing protection, dust mask.

### knife — high
- [UNLISTED_TOOL] steps 3/5: no magnet or file.
- [UNSAFE] step 5: oil quench with no lidded steel container, thermometer, face shield or Class B extinguisher → add them; quench outdoors.
- [UNSAFE] step 4: grinding a small blade with no vise, face shield, ear protection or respirator.
- [UNDERSPECIFIED] step 1: firebrick forge chamber, torch port, stand and ventilation not explained.
- [MISSING_DIM] steps 2/4: no blade/tang length, profile or pin spacing; no cobalt bit.
- [UNLISTED_TOOL] step 7: no hacksaw for pins, clamps or cure time.
- [CONTRADICTION] step 8: "finish it with oil" → only canola listed → boiled linseed or Tru-Oil.
- [UNDERSPECIFIED] step 6: oven temperature drifts → oven thermometer; temper right after quench.
- MISSING_BASICS: ruler, scribe, hearing protection, dust mask.

### leather-tool-roll — low
- [CONTRADICTION] step 9: burnishing oil-tanned leather doesn't work → veg-tan or edge paint.
- [UNLISTED_TOOL] step 4: nothing to scuff with.
- [MISSING_DIM] step 10: tie hole position not given.
- MISSING_BASICS: square.

### live-edge-coffee-table — medium
- [UNLISTED_TOOL] step 1: no chisel or wire brush.
- [UNLISTED_TOOL] step 2: router sled needs a saw, a hole cutter and construction screws; only short sheet-metal screws listed.
- [MISSING_DIM] step 2: sled frame and carriage sizes not given.
- [UNDERSPECIFIED] step 3: no shims or stops.
- [UNDERSPECIFIED] step 4: no mixing cups, sticks, gloves or epoxy cure time.
- [UNSAFE] steps 3/5: organic-vapour cartridges don't stop dust; no eye or ear protection.
- [UNDERSPECIFIED] step 7: pilot size for hairpin legs not given.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection, dust mask.

### magnetic-spice-rack — medium
- [UNLISTED_TOOL] step 1: nothing listed cuts steel → snips or hacksaw.
- [CONTRADICTION] step 3: "three magnetic discs" for 12 jars → one per lid.
- [CONTRADICTION] steps 1/4: plain steel strips have nothing to hold them to the fridge → adhesive-backed strip or VHB tape.
- [UNLISTED_TOOL] steps 2/4: no sandpaper, rags or alcohol.
- [UNDERSPECIFIED] step 3: epoxy cure time not given.
- MISSING_BASICS: tape measure, marker, safety glasses, work gloves.

### pallet-wall-planter — high
- [MISSING_DIM] step 3: no picket cut length or trough count; centre stringer prevents full-width floors.
- [CONTRADICTION] step 3: 5 1/2 in picket in a ~3 1/2 in gap → rip it or buy 1x4.
- [UNDERSPECIFIED] step 3: screw placement not given; edge screws split pickets.
- [CONTRADICTION] step 6: "top stringer" doesn't exist with stringers vertical; they won't line up with studs → 2x4 cleat or French cleat.
- [UNSAFE] step 6: 80–100 lb wet planter on two lags, bottom unsecured; no stud finder, pilot bit or socket.
- [UNLISTED_TOOL] step 1: no scrub brush.
- MISSING_BASICS: tape measure, pencil, square, dust mask.

### parallettes-pair — low
- [UNLISTED_TOOL] step 1: ratcheting cutter capacity not given; 1.90 in OD exceeds many → cutter rated ≥ 2 3/8 in OD. Cut list and fittings check out.
- MISSING_BASICS: marker.

### pegboard-tool-rack — medium
- [UNLISTED_TOOL] step 1: no saw.
- [MISSING_DIM] step 1: no cut list; 1/8 in pegboard needs mid supports.
- [CONTRADICTION] step 1: only 1 in pegboard screws to fix the frame to studs; no stud finder.
- [CONTRADICTION] step 4: holders, shelf bracket and shelf not listed.
- [UNDERSPECIFIED] step 3: hooks must be 1/8 in size.
- MISSING_BASICS: tape measure, pencil, square, safety glasses.

### pipe-desk-lamp — medium
- [UNSAFE] steps 3/4: step-bit drilling small round iron parts unclamped → vise, centre punch, cutting oil.
- [UNDERSPECIFIED] step 7: tightening after wiring twists the cord → pose and tighten before wiring; two wrenches.
- [CONTRADICTION] step 8: base is required, not optional; none listed → hardwood base and screws.
- [UNDERSPECIFIED] step 7: lacquer after wiring → lacquer before assembly.
- [UNLISTED_TOOL] step 5: no fish wire or tape.
- MISSING_BASICS: tape measure, marker, safety glasses, gloves.

### platform-bed-frame — high
- [CONTRADICTION] step 2: 8 rail ends, one set of 4 pairs → 2 sets.
- [CONTRADICTION] step 4: joist hanger screws poke through the rail and aren't rated → structural connector screws.
- [UNSAFE] step 1: 4x4 deeper than the saw cuts; no clamps or sawhorses → cut-and-roll method.
- [MISSING_DIM] steps 1/2: rail height and position on the legs not given.
- [UNLISTED_TOOL] step 4: no straightedge or level.
- [UNDERSPECIFIED] step 6: no brush.
- MISSING_BASICS: tape measure, pencil, safety glasses, hearing protection, dust mask.

### plyometric-jump-box — high
- [CONTRADICTION] steps 1/3/4: all panels cut to outside size with no allowance for 3/4 in ply; the box can't come out 20/24/30 → net panel sizes.
- [UNLISTED_TOOL] step 2: no 1 in spade bit.
- [UNDERSPECIFIED] step 4: screws into ply edges with no pilot or cleat.
- [UNDERSPECIFIED] step 5: "round them over" → no method; no brush.
- MISSING_BASICS: pencil, square, safety glasses, hearing protection, dust mask.

### plywood-bookcase — medium
- [CONTRADICTION] step 3: 319 1/2 in of edge banding needed, 300 in roll.
- [MISSING_DIM] step 8: back panel size not given.
- [UNDERSPECIFIED] step 5: router guide offset not explained.
- [UNLISTED_TOOL] step 1: no support for a full sheet. Rip math works.
- [UNDERSPECIFIED] step 9: no brush; no stud finder for the anti-tip kit.
- MISSING_BASICS: pencil, hearing protection, dust mask.

### potting-bench — high
- [MISSING_DIM] step 1: no panel, notch or bench sizes.
- [UNLISTED_TOOL] step 1: the notch needs a jigsaw.
- [CONTRADICTION] steps 2–5: two 2x4x8 can't yield the aprons, slats, shelf and rail → ~6 boards and a cut list.
- [UNDERSPECIFIED] step 3: 2 in screws give 1/2 in bite → 3 in exterior screws.
- [CONTRADICTION] step 6: re-screws the top already fixed in step 3.
- [UNLISTED_TOOL] steps 5–7: no bits, sandpaper/roundover or brush.
- MISSING_BASICS: tape measure, pencil, safety glasses, hearing/dust protection.

### rain-barrel-collection-system — medium
- [UNSAFE] step 1: a ~460 lb barrel overhangs 4 blocks; no levelling → gravel pad, 6 blocks, level.
- [MISSING_DIM/UNDERSPECIFIED] step 5: inlet hole never drilled or sized; mesh coverage unclear.
- [UNDERSPECIFIED] step 3: bulkhead needs an open-head drum; not specified.
- [MISSING_DIM] step 4: hose length not given.
- MISSING_BASICS: tape measure, marker, safety glasses.

### rocket-stove — medium
- Arithmetic checks out (tube, flat bar, angle, grate).
- [UNSAFE/UNLISTED_TOOL] step 2: freehand 45° grinder cuts with nothing holding the tube → vise or clamps, soapstone.
- [UNSAFE] steps 3/7: only helmet and gloves for flux-core welding and grinding → face shield, jacket, respirator, extinguisher.
- MISSING_BASICS: tape measure, soapstone, safety glasses, hearing protection.

### rolling-welding-cart — high
- Cut-list arithmetic checks out.
- [CONTRADICTION] steps 5/8: casters bolted to a frame 6 in off the floor never touch the ground → caster plates on the leg bottoms.
- [CONTRADICTION] step 6: no bottle platform; ~24 in clearance for a 40–46 in bottle → rear bottle deck.
- [UNSAFE] step 6: welding zinc-plated chain → bolt it on, or strip plating and wear a respirator.
- [UNLISTED_TOOL] materials: solid ER70S-6 wire with no gas → C25 and regulator, or flux-core wire.
- [UNDERSPECIFIED] step 4: angle corners can't butt → miter 45°.
- [MISSING_DIM] step 5: top frame can't be flush with 32 in and 44 in legs; no handle part.
- [UNDERSPECIFIED] step 8: caster plates wider than the angle.
- [CONTRADICTION] step 9: no degreaser listed.
- MISSING_BASICS: soapstone, hearing protection; also welding jacket, extinguisher.

### sandbag-training-set — low
- Arithmetic checks out.
- [UNDERSPECIFIED] step 2: doesn't say to subtract the bucket's weight.
- [CONTRADICTION] materials: utility knife never used.
- MISSING_BASICS: none.

### shoe-rack-bench — medium
- Cut-list arithmetic checks out.
- [CONTRADICTION/UNSAFE] step 6: 1 1/4 in screws through figure-8s pierce the 3/4 in seat → #8 x 5/8 in.
- [UNLISTED_TOOL] step 6: recesses need a Forstner bit.
- [MISSING_DIM] step 6: figure-8 count and positions not given.
- [CONTRADICTION] steps 3–4 vs summary: ~3 3/4 in shelf opening too low for boots → move rails.
- [UNLISTED_TOOL] step 5: no pilot/countersink bit.
- MISSING_BASICS: pencil, square, hearing/dust protection.

### shoe-shelf — high
- [UNLISTED_TOOL] step 1: drill is the only tool; no saw.
- [UNLISTED_TOOL] step 2: pocket holes but no jig or pocket screws.
- [CONTRADICTION] steps 1/4: three shelf boards cut, two installed; back panels not in the cut list.
- [MISSING_DIM/UNDERSPECIFIED] step 4: back panel size and fastening not given.
- [UNLISTED_TOOL] step 5: no sandpaper or brush.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing/dust protection, clamps.

### soil-moisture-monitor — high
- [UNDERSPECIFIED] step 4: Wi-Fi, webhook, RTC flag and deep sleep with no code, on a "first step" project → ship a complete sketch.
- [CONTRADICTION] step 5: USB plugs won't pass PG7 glands → larger/split gland, or splice inside.
- [MISSING_DIM] step 6: probe lead ~8 in; extension method not given.
- [UNDERSPECIFIED] step 5: perfboard with no layout, headers or standoffs.
- [UNDERSPECIFIED] step 6: indoor adapter on an outdoor outlet → in-use cover, or keep it indoors.
- MISSING_BASICS: safety glasses, marker.

### solar-shed-lighting-kit — medium
- [MISSING_DIM] step 5: fuse rating not given → 10 A.
- [CONTRADICTION] step 7: panel won't read open-circuit voltage while charging → measure before connecting.
- [CONTRADICTION/UNDERSPECIFIED] step 2: no lag screws, sealant or ladder for roof mounting.
- [UNDERSPECIFIED] step 3: MC4 plugs won't pass the gland → cut the extension, feed bare ends.
- [UNDERSPECIFIED] step 4: battery mount not described.
- [UNDERSPECIFIED] step 6: switch the positive lead only.
- MISSING_BASICS: tape measure, pencil.

### squat-rack — high
- [CONTRADICTION] step 1: offcuts make short feet and a short second plate → 23 1/2 in feet or a 7th board.
- [UNDERSPECIFIED] step 4: feet never doubled; positions and lag count not given.
- [UNLISTED_TOOL] step 4: no pilot or clearance bits for lags.
- [UNSAFE] step 3: 3 in deep hand-held bores must line up between stands → guide block, mark posts together.
- [MISSING_DIM] step 3: top hole not given.
- [UNSAFE] step 7: load-bearing with no rated maximum, load test, bolt checks or spotter warning.
- [CONTRADICTION] materials: J-hooks qty 2 pairs, 1 used.
- MISSING_BASICS: pencil, hearing protection, dust mask.

### steel-coat-rack — low
- [UNLISTED_TOOL] steps 2–3: nothing to hold a heated rod → locking pliers or tongs.
- [MISSING_DIM] step 5: hook heights and staggering unclear.
- [UNDERSPECIFIED] step 5: hook orientation and weld not given.
- [UNDERSPECIFIED] steps 1/4: acetone near torch and arc → let it flash off, keep the can away.
- MISSING_BASICS: soapstone, combination square, hearing protection.

### steel-pipe-bookshelf — high
- [CONTRADICTION] steps 4–5: nipples can't thread between two flanges already screwed down → screw bottom flanges, thread nipples, thread upper flanges onto them, then screw the shelf down.
- [CONTRADICTION] step 3: three 32 in shelves from one 96 in board with zero saw cuts → 31 1/2 in or a 10 ft board.
- [MISSING_DIM] step 4: "1 1/2 in from each corner" hangs the flange off the edge → centre 2 in from each edge.
- [UNLISTED_TOOL] steps 3/4/6: no square, pilot bit, stud finder, rags or brushes.
- MISSING_BASICS: tape measure, pencil, square, safety glasses, hearing protection, dust mask, chemical gloves.

### steel-plant-stand — medium
- [CONTRADICTION] step 7: slat screws poke through the cedar; heads can't pass 3/16 in holes → 3/8 in access hole, #8 x 5/8 in pan-heads.
- [UNLISTED_TOOL] step 7: no wood saw.
- [UNDERSPECIFIED] step 5: leg position and weld faces not given.
- [UNSAFE] step 7: ventilation warning comes after the welding; no extinguisher or glasses.
- MISSING_BASICS: tape measure, soapstone, safety glasses, hearing protection.

### tomato-cages — high
- [CONTRADICTION] step 1: a 6 x 3 ft piece fits once per 5 x 10 ft roll → 2 cages, not 6 → one 36 in x 50 ft roll.
- [CONTRADICTION] step 3: "Crimp the top ring… to a 5 ft circle" → 6 ft of mesh makes ~22 in → state the real intent or drop it.
- [UNDERSPECIFIED] step 2: overlap and wire-tail method not given.
- [MISSING_DIM] step 4: stake depth not given; 12 bought, 6 used.
- [UNLISTED_TOOL] steps 2–3: no pliers.
- [UNSAFE] step 1: sharp flying cut ends → gloves and glasses.
- MISSING_BASICS: tape measure, work gloves, safety glasses.

### weight-plate-tree — medium
- [CONTRADICTION] step 5: horns 12 in apart for ~17.7 in plates → collide → alternate faces or space ≥ 19 in.
- [UNDERSPECIFIED] steps 4–5: square-cut end won't sit at 15° → miter the welded end.
- [UNSAFE] step 5: cantilevered horns with no full-perimeter weld or load test.
- [UNLISTED_TOOL] steps 5–6: no chipping hammer, wire brush, acetone or extinguisher.
- MISSING_BASICS: tape measure, soapstone, hearing protection, ventilation.

### welded-fire-pit-ring — high
- [UNLISTED_TOOL] step 2: step bit but no drill.
- [UNLISTED_TOOL] step 3: 36 in round form not listed.
- [CONTRADICTION] step 6: hoop needs ~114 in; bars are 72 in; orientation not given → butt-weld two bars, wrap vertically.
- [UNDERSPECIFIED] step 4: angle magnets can't hold curved sheets edge to edge → locking C-clamps.
- [MISSING_DIM] step 2: vent slot count and position not given.
- [UNSAFE] steps 1–2: unclamped cut-off wheel work; no extinguisher.
- MISSING_BASICS: tape measure, soapstone, hearing protection, wire brush.

### wine-rack-wall-unit — high
- [UNDERSPECIFIED] step 5: box has no back to mount the cleat; ~90 lb hangs on a board edge → add a hanging rail.
- [UNDERSPECIFIED] step 4: lattices glued only at 45° end grain under ~70 lb → screws or brads.
- [UNDERSPECIFIED] step 4: no method to trim an assembled lattice → cut slat ends before glue-up.
- [CONTRADICTION] step 2: lattices need ~785 in; 768 in bought → 10 boards.
- [UNLISTED_TOOL] step 3: dado stack needs a dado insert and a saw that accepts it.
- [UNSAFE] step 5: no oily-rag warning.
- MISSING_BASICS: pencil, square, dust mask, countersink bit.

### workbench-with-front-vise — high
- [UNSAFE] step 2: sixteen 74 in freehand edge rips with a circular saw → table saw, guided ganged rip, or plane.
- [CONTRADICTION] step 3: 16 boards on edge make 24 in, not 22 → ~23 1/2 in or 15 boards.
- [MISSING_DIM] step 5: stretcher count, lengths, height and bolt layout not given; 8 bolts for 16 → state them.
- [UNDERSPECIFIED] step 5: bolt into end grain needs a nut pocket; no long bit.
- [UNDERSPECIFIED] steps 4–5: top never attached to the base.
- [UNSAFE] steps 4–5: top and legs thicker than the saw cuts.
- [UNLISTED_TOOL] steps 6/8: Forstner bits too short for the bores → extension or auger bits.
- [MISSING_DIM] step 7: parallel guide, mortise, slot and pin sizes not given; no hacksaw.
- [CONTRADICTION] step 6: no fasteners for the screw nut or hub.
- MISSING_BASICS: tape measure, pencil, safety glasses, hearing protection, dust mask, straightedge.
