# Battle Theatre: owner tutorial

Staging build (its 8-character id is in the zip file name and in the page's lower-left corner) · Gettysburg, 26 June to 14 July 1863 · written 11 November 2026, revised 2 January 2027 against the controls the page now has

This guide is for you, the owner. It assumes no programming. It says what the Battle Theatre is, how to open the test copy, what every control does, what the marks mean, what this build does not do yet, how to put it on Netlify by drag and drop, and what to check afterwards. Where something is built but not yet seen working on real hardware, the guide says so in plain words.

## 1. What it is

The Battle Theatre is a separate page, apart from the Gettysburg Interactive Map. You fly a free camera over a model of the ground at Gettysburg and move through time, minute by minute, from 26 June to 14 July 1863. There is also an epilogue chapter for 19 November 1863. Figures stand for soldiers, horses and guns. Units arrive by marching in along a road; none appears before the earliest time the record allows. Every mark says how well the record supports it, and where the sources disagree you choose which account to follow.

Three things to hold on to:

- **Nothing is hidden.** What the record does not give is shown as an open gap, not guessed.
- **The ground is a reconstruction, not a record of 1863.** It starts from a 2022 aerial photograph and 3D Elevation Program heights. Mapped later features (buildings, roads, paths, monuments and the like) are painted out of the photograph and recorded earthworks and road cuts are levelled, but whatever those layers do not map (later fences, tracks, ponds, grading) still shows, and 1863 trees that are gone are not added. The About drawer gives the full statement and its open gaps.
- **The map site is untouched.** The Virtual Walkthrough and Monuments sections are used only as places to fly to. Nothing in them is changed.

## 2. Opening the test copy (staging site)

1. Deploy the zip to a new throwaway Netlify site (section 9). Netlify gives you an address ending in `netlify.app`.
2. Open that address. The root page forwards to `/app/index.html`.
3. Press **Enter the Battle Theatre**. The first visit takes a while while the figures are built, and the loading card says which step it is on. The time has not been measured on a real graphics card; in software rendering on a busy machine it took several minutes.
4. The lower-left corner shows "Battle Theatre staging build" and an 8-character id. It must match the id in the zip file name. This tells you which build you are looking at.
5. **Return to the map** (landing page) and **Back** (top bar) leave the theatre.

![The landing page on a dark background: the small line Gettysburg, Pennsylvania, 26 June to 14 July 1863, the large title Battle Theatre, a short description, a gold button Enter the Battle Theatre and an outlined button Return to the map. Below them three columns headed Ground, Figures and Time say that the ground is a reconstruction and not a record of 1863 (a 2022 aerial photograph and 3D Elevation Program heights, with mapped later features painted out and levelled, what the maps do not hold still shown, and the true 1863 shape of the ground not shown), that a unit is drawn only where the record gives it a road and a place and the rest are marked open gap, and that time is local mean time with night dimmed, never black.](tutorial-shots/01-landing.jpg)

Useful additions to the address:

| Add this | What it does |
|---|---|
| `#theatre` | opens straight into the theatre |
| `?api=webgl2` | the WebGL2 renderer. **This is the default**: it is the only one that draws the weather and effects (see section 8), so the page opens on it without this addition |
| `?api=webgpu` | asks for the WebGPU renderer instead. The weather and effects are not drawn there and the picture has not been seen (section 8); a notice in its own box under the top bar says so at every window width (top of the picture on a wide window, just above the time bar on a narrow one); the About panel says it too |
| `?api=auto` | WebGPU first, WebGL2 if WebGPU is not available |
| `?audioLabel=pdf` or `?audioLabel=panel-only` | previews either sound-marking option; the default is `pdf`, the badge on the sound (section 6) |
| `?structures=off` | leaves the reconstructed structures out for this visit (the Views drawer then says so) |
| `?ext=off` | leaves out the added layers and panels for this visit |
| `?smokebank=off` | leaves out the smoke banks of a sustained cannonade for this visit, so that every gun shot gives only its own puff of smoke, as before the banks were added (section 8, Effects) |
| `?history=stub` | the older placeholder layer: 992 stand-in units, every one labelled "Modelled placeholder". For comparison only |

Use a desktop browser, Chrome preferred. The page works on a phone (a touch pad appears), but it has been checked only in software rendering and emulation.

## 3. The screen

- **Top bar.** Back, the title, a ribbon (on a window wider than about 1,700 pixels it reads "Version 0 of the record" and then the number of units that have no place, read from the same count as the count line on the clock face: with none, it says "no unit is without a place (open gap: none); losses and kit are procedural shares". On any narrower window, 1440 pixels included, the ribbon keeps only its first words, "Version 0 of the record", with no ellipsis, and the rest of its sentence is not shown; the ribbon never runs under the tools), and the tools: Events, Views, Sources, Evidence, a film button (an icon only; its screen-reader name is "Film"), About and Settings. A further tool, **More**, stays hidden until a layer or panel has been added to the visit, or a part of the page failed to start; it then lists them, with the switches of the added layers.
- **Clock face, upper left.** Date, time (local mean time; no standard time existed in 1863), the conditions chips (sun, moon, sky, rain, temperature) and a count line: how many figures in how many placed units are on the field now, and how many units have no place in the record.
- **Time dock, bottom.** Play and pause, previous and next event, slower and faster, the speed readout, the scrubber with its day-and-night strip, the "Latest event" line and the chapter button at the right (Epilogue, section 4).
- **Position not documented strip, just above the dock.** Shown while the Evidence marks are on. It lists, as open-gap marks, the units for which the record gives no place. It is labelled as not the field: a mark here has no position, is not counted as present, and opens the unit's card (whose Fly to and Follow buttons are then greyed out).
- **Vegetation notice, left, under the clock face.** While the vegetation of July 1863 is shown it carries a plausible-procedural mark and the words "Vegetation of 1863 shown" (on WebGPU it says the vegetation is not drawn, because it is drawn on WebGL2 only). It reads in full for about eight seconds and then folds to one line; **Details** unfolds it again, and **Fold** folds it. Unfolded it says how many fields are documented, how many are placed by a rule and how many are drawn from the district's crop mix, and offers **About it**, **Show tiers** and **Hide**. Near the men it adds that crowns are thinned where you look so the men under them show; no tree is moved or removed.
- **Evidence legend, left, under the notices.** The four tier marks and "Click a mark for its sources", shown while Evidence is on.
- **Open-gap note, lower right.** While Evidence is on, a note names what the record has no place for and so is not drawn (for example a work with no place) and says where it is listed.
- **Card, left.** Appears when you click a unit or a structure (below the clock face). A unit's card has a close button, Fly to and Follow, and among its rows "Leaves the field": where the record gives no departure, the row carries a plausible-procedural mark, says that the end drawn (15 July, 00:00, the end of the campaign and battle chapter) is a drawing convention and not a departure from the record, and names its register entry, EG-UI-0003 (the true departures stay an open gap; the row is further down the card than the part the picture below shows); a structure's card has Fly to and, where the record gives more than one reading, a drop-down of readings.
- **Epilogue note, lower centre.** In the epilogue chapter a boxed note stands over the picture while the scene is in view: a plausible-procedural mark, the words "RECONSTRUCTED, not documented", the number of figures drawn, how many of the scene's source conflicts show a display start (none is a chosen default), the programme row now running with its tier, the sound delay to the lectern and, before 09:00, a line that nobody is on the grounds yet. The note is placed by measuring the boxes around it: it stands right of the left column, left of an open drawer, and above the time dock and the open-gap note (in the cinema view, above the caption and the notes at the lower right), so it is whole at every window size.
- **Drawer, right.** Opens when you press a tool. One drawer at a time; Esc closes it.

![The Battle Theatre seen from above at 13:30 on Friday 3 July 1863: modelled fields and woods around Gettysburg with many small purple triangle marks (the plausible-procedural tier) and green and dashed gold outlines on the units. The top bar shows Back, the title, a ribbon reading Version 0 of the record, and the tools Events, Views, Sources, Evidence (switched on), a film icon, About, Settings and More. At upper left the clock face shows 13:30 with chips for day, moon, mostly cloudy and about 86 degrees, and the line 172,549 figures, 620 units placed on the field. Below it are the vegetation notice, the evidence legend with Documented, Inferred, Plausible-procedural and Open gap, and at lower right a note about an open gap. The time dock at the bottom has play, previous and next event, speed 1x, the Latest event line, the Epilogue button and the scrubber from 26 June to 14 July.](tutorial-shots/02-overview.jpg)

![A close view over a road on the field: a column of many small soldier figures marches in file beside long lines of figures, with labels 19 IN on the column and labels for a wall and a building. At left, under the clock and the vegetation notice, stands the card of 19th IN (Meredith's Iron Brigade) with a close button and a note headed Placed that explains its approach road and says the slot and formation are plausible-procedural. The evidence legend is below the card.](tutorial-shots/03-unit-card.jpg)

## 4. Controls

### Moving the camera

| Input | Action |
|---|---|
| W A S D | fly |
| Q and E | down and up |
| arrow keys, or drag with the mouse | look |
| Shift | faster |
| mouse wheel | move forward or back |
| Home | back to the whole field |
| touch | a round pad (move) and two buttons (rise, sink) |
| click or tap a unit or structure | opens its card; Esc clears it |
| Fly to, Follow (on a unit's card) | Fly to moves the camera to the unit; Follow keeps the camera on it as it moves, and any camera input ends the flight or the following |
| Whole field (Views drawer) | the same as Home |

### Time

| Control | Action |
|---|---|
| Scrubber | drag, or use the arrow keys, to any minute from 26 June to 14 July. While you drag, the picture follows; releasing replays the effects for that minute |
| Play or pause | button, or the Space bar |
| , and . | 10 minutes back or forward (with Shift, one hour) |
| [ and ] , or the previous and next buttons | jump to the previous or next timeline event |
| Speed | slower and faster buttons, or the - and + keys. Steps: 0.25, 0.5, 1, 2, 4, 8, 15, 30, 60 times real time. Seconds show on the clock only at 1x or slower, or when paused |
| Epilogue button | at the right of the dock, labelled "Epilogue · 19 Nov 1863 ▸"; goes to 19 November 1863 through a time jump: for about 3.6 seconds a dark veil with a turning swirl covers the field, and a box on it says "time jump (a presentation device, not history)" with a plausible-procedural mark, that it is a camera rise and a swirl from the night of 4 July 1863 to 19 November 1863, that the world between the two dates is not animated and that no event outside Gettysburg is shown, and lists five changes of the ground between the dates (S-080 to S-083 and S-085, each with its documented or inferred mark). With Reduce motion on, the swirl does not turn and the same captions show for the same time. In the epilogue the button reads "◂ The campaign and battle" and goes back to the night of 4 July. The epilogue rows carry no time of day that the record establishes, so it opens at midnight and says so. The scrubber then covers 18 to 19 November and the "Latest event" line names the last epilogue row placed on the clock, or says that no row is placed before that time |

The strip behind the scrubber shades day and night, draws the moon, and marks each timeline event with a tick in its tier colour. Selecting an event shows its window as a pale band. A dashed line with a small marker stands at the night of 4 July, where the epilogue chapter is entered, and is labelled "Epilogue chapter ▸ 19 Nov" when the strip is wide enough. The day labels (26 Jun, 27, 28 ... 14) thin out on a narrow screen.

![The epilogue chapter at 00:00 on Thursday 19 November 1863. The clock face reads Local mean time, epilogue chapter, with chips for night, the moon and No weather record, then the heading The army's July units are not drawn in the epilogue and a note that the armies had left in July, no held source puts them at Gettysburg on 18 or 19 November, and that the November escort, cordon and wounded soldiers are drawn as a marked reconstruction (plausible-procedural, not documented). The field is dark, with the ground, the town masses and the works and mark outlines but no soldiers. The Latest event line reads 18 Nov 23:00, Lincoln goes to Seward, and the Glee Club serenades. The button at the right of the dock reads The campaign and battle, and the scrubber covers 18 and 19 November. At the foot of the picture the note of the scene says Epilogue, 19 Nov 1863, Plausible-procedural, RECONSTRUCTED, not documented: 15,000 figures, the platform and the people on it are drawn, not recorded, and that nobody is on the grounds yet because in this reconstruction the crowd walks in from 09:00; the whole note shows, above the time dock and clear of the open-gap note at the lower right.](tutorial-shots/12-epilogue.jpg)

![The time jump between the battle and the epilogue. The whole picture is a dark veil crossed by broad gold spirals. In the middle is a box headed time jump (a presentation device, not history) with a Plausible-procedural mark, a line saying it is a camera rise and a swirl from the night of 4 July 1863 to 19 November 1863, that the world state between the two dates is not animated and that no event outside Gettysburg is shown, and five lines S-080, S-081, S-082, S-083 and S-085 about the land bought by Wills, the bodies moved to the new cemetery, the grounds laid out, the platform built and the season turning, each with a Documented or Inferred mark.](tutorial-shots/16-time-jump.jpg)


### The epilogue scene (19 November 1863)

From 09:00 on 19 November the epilogue chapter draws the dedication of the Soldiers' National Cemetery: a crowd one figure to a person, the platform and the people on it, the President at the lectern and a line of troops along the grounds (the escort and cordon of November and the wounded soldiers of the York Hospital delegation). **None of this is documented as drawn.** The record gives a range of 15,000 to 40,000 for the crowd and says nothing of any person's place; so the figures, the platform and the people on it are a reconstruction, marked plausible-procedural, with the words "RECONSTRUCTED, not documented" on the note over the picture. The display starts at 15,000 figures (the low end of the range) and every figure is a person: none is capped. Before 09:00 nobody is on the grounds; the crowd walks in from 09:00. The clock face says "The army's July units are not drawn in the epilogue": the units of the battle had left Gettysburg and no held source puts them there in November. The soldiers you do see (the cordon round the crowd, the escort units the record names and the delegation of about fifty wounded soldiers) are the November group of the scene, drawn as a marked reconstruction (plausible-procedural, "RECONSTRUCTED, not documented": their number and dress are not established); they are not units of the order of battle.

The scene's switch is in **More**, "Epilogue: the crowd, the platform and the President" (ticked at entry; the scene shows only in the epilogue chapter), and its panel is **Epilogue scene, 19 Nov 1863**. The panel has four buttons: **Front row** (a camera in the crowd looking at the platform), **The stand from above**, **Go to the start of the exercises** and **Go to the President's remarks**, then the sound delay from the lectern to the camera (distance divided by the speed of sound, shown as a range because the air temperature of the day is not established). Below are, in order: the source conflicts of the scene (12 sets, for example the President's train on 18 November and the lodging that evening: every option stays selectable, each shows its tier and strength, none is the chosen default, and the one shown when you open the page is labelled a display start and not a choice); the crowd table (one card for each group of the crowd with its figure count, tier, marker and register entry, then the total drawn, which is one figure to a person and never capped, and the ground the crowd covers); the programme E-006 to E-013 in the printed order with the row now running; the President and the platform party (no appearance and no voice is established for anyone); the dress classes (each names the kit unit it is taken from, with the items of that person's own kit and their tiers; hair, hands, face, a bandage on some of the wounded and a soft ground shadow for each person are procedural parts, drawn the same way for everyone, and no face is a likeness of anyone, the President's included); the states S-080 to S-088 of the ground; the time jump's captions; and the lookups that failed, recorded, with nothing filled in. A time-skip is shown where the record says so (the oration ran nearly two hours; the film shows its opening and skips to its end, and says it does).

![The Epilogue scene panel open at the right of the front-row view on Thursday 19 November 1863 at 13:30. Its title is Epilogue scene, 19 Nov 1863, with a button back to all added layers and panels, a paragraph saying that every value is a quotation of the evidence ledger, a lead-only figure or a procedural parameter marked RECONSTRUCTED, not documented, and that no scenario is the chosen default. Below are the buttons Front row, The stand from above, Go to the start of the exercises and Go to the President's remarks, the sound delay of 46.6 to 48.3 ms from the lectern, and a heading Sources that conflict with the first two sets, Arrival of the President's train on 18 November and Lodging on the evening of 18 November, folded. Behind the panel several figures stand on a low brown platform in dark grey coats and hats, one at a lectern; the note of the scene stands whole between the left column and the panel, above the time dock; the open-gap note at the lower right runs under the panel but the note of the scene does not.](tutorial-shots/17-epilogue-panel.jpg)

![The stand from above at 13:30 on 19 November 1863: a dense crowd of very small figures fills the lower half of a grey-brown, dark field and the lower edge of the picture, and a small platform building stands above it at the centre. A thin line of figures in blue runs along a curve across the upper ground. At the left the clock face reads Thursday 19 November 1863, 13:30, local mean time, epilogue chapter, with night and moon chips replaced by day, sun 26 degrees up, moon 68 percent lit, and the chip No weather record, and the heading The army's July units are not drawn in the epilogue with the note that the November escort, cordon and wounded soldiers are drawn as a marked reconstruction. The note of the scene, at the foot, says Epilogue, 19 Nov 1863, Plausible-procedural, RECONSTRUCTED, not documented: 15,000 figures, and lists programme row E-009, Oration, by Hon. Edward Everett, Documented, with a time-skip line and the sound delay; the whole note shows above the time dock and clear of the open-gap note at the lower right. The dock reads The campaign and battle and the scrubber spans 18 and 19 November.](tutorial-shots/18-epilogue-crowd.jpg)

![The front-row view at 13:30 on 19 November 1863: at the centre four figures in dark coats and hats stand on a brown platform, the tallest of them behind a lectern; a line of small purple and gold marks runs across them. In the foreground at the bottom are the heads and hats of two figures of the crowd. The clock face, the vegetation notice, the evidence legend and the note of the scene are as in the picture before, and the note of the scene shows whole, with its sound delay line, above the time dock and clear of the open-gap note at the lower right.](tutorial-shots/19-epilogue-front-row.jpg)

### Cinema view and the director's film

Press **C** to enter or leave the cinema view, which hides the panels and closes the frame in (letterbox, vignette). The film button in the top bar enters the cinema view and starts the director's film; pressed again it leaves. The film is a short list of shots; each caption names the timeline row it is anchored to, that row's own tier, and says the camera is the director's choice (nothing about where the camera stood is in the record). A shot of a registered gap says so on the picture for as long as it runs, and a short "beat" at the same moment as the shot before it is described as another way of looking at it, not a new event. A screen reader announces each shot as "Shot n of N".

Move the mouse in the cinema view and a row of numbered chapter chips appears, one per shot, with a **Pause** chip (it reads **Resume** while paused) and a **Leave the film Esc** button; choosing a chip plays the film from that shot on. The chips stay while one of them has the keyboard focus.

| Key | In the cinema view |
|---|---|
| C | enter or leave |
| [ and ] | previous or next shot (with no film running, ] starts the film at the first shot and [ at the last chapter) |
| P | pause or resume the film |
| M | the mark on each man: light or full strength (it stays on every man) |
| Esc | leave |

Touching the camera, the keyboard or the mouse stops the film at once. Every camera effect (blur, depth of field, handheld drift, flare, fringe, blast jolt) has its own switch in Settings, is marked there as a director's effect, and is off under Reduce motion. None adds or hides a unit, mark or gap.

![The cinema view. Black bars close the frame above and below a low view over fields and a wood. At lower left the caption reads Wednesday 1 July 1863, 10:00:02 local mean time, McPherson Ridge: Cutler's brigade north and south of the pike, anchored to timeline row T1-097 (documented, seeded_unverified), with the lines that camera, cut and pacing are the director's choice and that the record gives no viewpoint. The vegetation notice and the evidence legend stay at lower right, and an open-gap note at upper right.](tutorial-shots/15-cinema.jpg)

### More (drawer), the added layers and panels

**More** appears in the top bar once the page has added layers or panels. Its drawer, "More layers and panels", holds the layer switches, the list of added panels, and, if any part could not start, a list "Not running in this visit" with the reason (leaving the theatre and entering again starts them afresh). The same switches are repeated in Views under the structure switches, headed "More layers". In this build:

- **Later memorials (post-battle; not part of the 1863 scene)** is a switch that is off at every entry. Switched on, it draws the site's monuments, memorials, markers and tablets as flat marks over the picture, each labelled as a later memorial; the year each was put up is not in the site's data and is an open gap. Its panel is "Later memorials".
- **Tour stops** is a panel only: the 16 stops of the site's Virtual Walkthrough as camera positions. Choosing a stop flies there and puts one labelled pin over the picture; the pin has a close button.
- **Vegetation of July 1863** is on at entry. Its switches are the vegetation itself, "show the tier on the ground" (off at entry), the ground cover (fields, woodlot floors) and the trees (both on at entry) and, on WebGL2, "standing crops near the camera" (off at entry). Its panel holds the source conflicts about the vegetation as choices, a card for the ground under the cross-hair, places to look at, the tiers and the gaps.
- **Epilogue: the crowd, the platform and the President** is on at entry and only has an effect in the epilogue chapter. Its panel is **Epilogue scene, 19 Nov 1863** (section 4, The epilogue scene).

![The More drawer, titled More layers and panels. Under Layers are tick boxes for Later memorials (unticked), Vegetation of July 1863 (ticked), its tier on the ground (unticked), its ground cover and trees (ticked), standing crops near the camera (unticked) and Epilogue: the crowd, the platform and the President (ticked). Under Panels are the entries Later memorials, Tour stops, Vegetation of July 1863 and Epilogue scene, 19 Nov 1863.](tutorial-shots/08-more.jpg)

![The panel Vegetation of July 1863 with a button back to all added layers and panels, a note that everything drawn is a reconstruction and carries its tier, and tick boxes to show the vegetation, the ground cover, the trees, the tier on the ground, standing crops near the camera, and a feathering option.](tutorial-shots/09-vegetation-panel.jpg)

### Events (drawer)

Titled "Timeline events". It lists all timeline rows (this build: 691 plan rows and 14 rows of the epilogue chapter), with a count line and a note that the rows are plan rows and not distinct events, because the plan's tables overlap, and a note of how many rows and how many parts of rows are source-checked. Search by words or id, filter by tier (four buttons, one per mark), pick a day ("All days" by default), or tick **Timed only**. A block at the top counts the open gaps of the epilogue chapter; its rows are listed under their own dates. Click a row to jump to its time. A row with no clock time shows "Time not recorded" with the printed phrase, and is not placed on the minute scale. The selected event shows its text, the time as printed, its window, other times given, the plan page, and a link to its evidence-gap entry if it has one. Every row is marked "Seeded, unverified" until checked against a primary source (a row that has been checked says "Source-checked"). Where the timeline audit found competing values for a row, or gave it a tier of its own, the selected event also shows "Audit tier" and a table of the competing values with none chosen; the choice is made in Sources and does not change the theatre.

![The Events drawer, titled Timeline events, open at the right of the field. It holds a search box, four tier filter buttons (Documented, Inferred, Plausible-procedural, Open gap), an All days drop-down, a Timed only tick box, a folded block on the epilogue chapter's 10 open gaps, a note that 691 rows are plan rows and not distinct events with a link to register entry EG-0006, a note on how many rows are source-checked, and the first date heading of the list.](tutorial-shots/04-events.jpg)

### Views (drawer)

Four tabs: **Tour stops** (from the site's Virtual Walkthrough, with a **Whole field** button), **Monuments** (with search, a Union, Confederate or Other filter and Show more), **Units** (search the units on the field right now; a unit is listed only while it is present, and below them the units with no documented place are listed as open gaps with their register entries) and **Saved** (**Save this view** stores the current camera; each saved view has a remove button; saved views stay in this browser only). The tab names show the counts of tour stops and monuments. Places outside the loaded ground are greyed out and say so.

At the top of Views is **Structures (reconstruction)**: switches for roads and rail, fences and walls, buildings, borough masses, markers (labelled poles for places known only as a point, bridges and fords) and works, each with its count, and a folded list, "Not drawn, and why". A pole is never a building. Layers added to the visit get their own switches just under these.

![The Views drawer open at the right. Under the heading Structures (reconstruction) are tick boxes for Roads, lanes and railway, Fences and walls, Buildings, Borough building masses, Markers and Works, each with its count, and a folded line Not drawn, and why. Under More layers are the switches Later memorials (unticked) and Vegetation of July 1863 (ticked).](tutorial-shots/05-views.jpg)

![A low view along a fence of rails running across a field, labelled Fence line FN-0014. At left is the card Fence line FN-0014 with a note on what fences and walls are, the plausible-procedural tier mark, the identifiers FN-0014 and FEN-rx-nps-rot-lines, and the rows Time, State now (Standing, placed by rule, no transition printed) and Shown as.](tutorial-shots/11-structure-card.jpg)

### Evidence (button, or the O key)

Outlines every unit by tier and shows a legend. **The marks are on when the page opens**; the button switches them off and on, and announces the change to a screen reader. Click a mark for its sources and its evidence-gap entry. Colour is never the only signal: each tier also has its own shape and line pattern. In the cinema view the marks stay on (M makes them light or full).

### About (button, or ? or H)

Titled "What you are seeing". It explains what is placed and what is an open gap, modelled approaches, what comes from records (sky, conditions, timeline, places to fly to), the ground and the structures, the tier definitions, a block of scene marks for the minute on the clock, the key list, and a data table: source of units, events accepted and refused by the arrival rule, seed, input hash, current source choices and the renderer in use.

![The About drawer, titled What you are seeing. It opens with a paragraph describing the model, a box headed Right now giving the time and the count of 172,549 figures in 620 placed units, and the start of the section What is placed, and what is an open gap.](tutorial-shots/07-about.jpg)

### Settings (drawer)

| Setting | Meaning |
|---|---|
| Night floor (never black) | the darkest the picture may get (15 to 60 percent; default 38). Night is dimmed, never black |
| Low-light adaptation | on by default, with its tier mark. Lifts only the darkest minutes (a low moon, starlight alone); bright nights, twilight and day are unchanged and the colour stays blue; the note under it says in plain words that it is a presentation choice and how large the shadow lift is |
| Resolution | 50 to 100 percent of the screen size. Lower it on a slow machine |
| Close-up and mid detail distance | how far from the camera the detailed and middle-detail soldier drawings reach |
| Show works (fences, earthworks) | on or off; the same switch as Works in Views |
| Reduce motion (no flights, no rain streaks) | follows your system setting until you change it |
| Cinema view: depth of field, motion blur | a soft distance behind the subject, and blur from the camera's own moves. The lens focuses on the first rank of men in the middle of the picture; when none stands there it now focuses on the nearest unit in the picture, so the men you are looking at stay sharp and the far ground and sky soften. Cinema view only; off under Reduce motion |
| Cinema view: handheld drift | a very slight sway of the camera, as if held. Repeats exactly when you scrub back to the same minute. Off at faster than real time and under Reduce motion. A director's effect, not a measurement |
| Cinema view: sun lens flare | a soft glare and a few ghosts when the sun is in the picture and not hidden by the ground; weaker under cloud. Off under Reduce motion. A director's effect, not a measurement |
| Cinema view: colour fringe | a faint red and blue-green tint at the edge of the frame, like a lens. Off under Reduce motion. A director's effect, not a measurement |
| Cinema view: gun blast jolt | a nearby gun jolts the camera when its sound arrives (distance divided by the speed of sound). Needs sound on; off above 8x. A director's effect, not a measurement |
| Sound | the whole sound panel is at the foot of Settings (section 6) |

![The Settings drawer scrolled to its Picture part, open at the right of the field: sliders for Resolution (100 percent), Close-up detail distance (40 m) and Mid detail distance (300 m), then tick boxes, all ticked, for the cinema-view effects: depth of field, motion blur, a slight handheld drift, sun lens flare, colour fringe and a nearby gun's blast jolt, each of the last four marked as a director's effect, not a measurement. The heading Marks is just visible at the foot.](tutorial-shots/10-settings.jpg)

## 5. Where the sources disagree (68 conflicts)

Open **Sources** (its title is "Where sources disagree"). This build lists 68 conflicts: the 47 of the plan, C-001 to C-047; five weather conflicts; the carried conflicts about gun detachment distance and about when batteries fired (nine); and seven conflicts about the road a unit came by. Below them come the timeline rows with competing values (14 in this build; no default is chosen for any), a source catalog (sources the record names but the project has not read, each with its tier and register entry) and a block of readings for how the structures follow the conflicts. Search the list by id or topic; the line under the search box counts what matches. Each entry shows the values as printed, the value the plan recommends, and a drop-down. Some entries carry a chip that says how the default is drawn: Window, Range, Unresolved set or Gap.

![The Sources drawer, titled Where sources disagree. Its opening paragraph says that 54 of the 68 entries open on a default chosen under delegated authority, reversible by the owner, and that the other 14 open on the plan's own recommended value, pending the owner's decision. The drawer shows the label Delegated defaults, the buttons Back to the delegated defaults and Switch to the PDF's recommended values, a search box reading Search 68 conflicts, the count 68 of 68 conflicts and 14 of 14 timeline rows, and the first entry, C-001 Meade reaches Gettysburg, with its printed values and a drop-down.](tutorial-shots/06-sources.jpg)

- **Entries with a delegated default open on it, and it is reversible by you.** On 11 November 2026 the pending decisions were delegated, and the 47 defaults are recorded in `GOVERNANCE/decisions/conflict_defaults.json` and in the delegated-decisions file. For most conflicts the default follows the Official Records value; where no source supports any value, the plan's value stays first and is marked plausible-procedural with its gap. Each entry shows its tier mark and the words "Default chosen under delegated authority, reversible by the owner", with the reason under "Why this default". These are not your decisions; you can overrule any of them.
- **Nothing is removed.** The plan's recommended value, every printed value and the values added from the record stay in the drop-down. The entries with no delegated default (14 in this build, the weather, gun and fire-time conflicts among them; the drawer counts them in its first paragraph: 54 of the 68 open on a delegated default) open on the plan's value or on the stated rule view (no report preferred), pending the owner's decision. For a conflict about a unit's road, the starting view is the delegated choice and every other road stays selectable.
- **To see the plan's values instead:** press **Switch to the PDF's recommended values** (every entry at once), or "Use the PDF's recommended value" under one entry.
- **To switch the view:** pick another value in the drop-down. The label at the top shows how many choices differ from the delegated defaults. The theatre follows the choice where it can: entries marked "Used in this preview" change what you see (they move the arrival gates linked to them, by a clock the value prints or a labelled convention). The rest are carried and listed but do not yet change the picture. A value with no clock, such as "mid-afternoon", leaves the gate where it is and the card says so.
- **To go back:** **Back to the delegated defaults** returns every entry to its default ("Use the delegated default" does one entry).
- **Your choices are not remembered.** They last for the visit. There is no button yet that makes a new default for everyone.
- **A default can move the picture.** Where a default prints a clock (for example II Corps at 06:30 on 2 July, Humphreys at 01:00), the units linked to that conflict arrive by it, never earlier than the record allows; a default with no clock leaves the arrival gate where it is, and the card says so. Switching to the plan's values moves them back.
- **Other delegated defaults.** Gait basis (Wheeler 1863 for cavalry, the 1863 artillery manual for horse artillery), the Confederate battle flag with 13 stars (12 stays selectable), the works defaults of DD-02 to DD-05 (breastworks built on screen in the Official Records window; walls that already existed get no construction), and the sound marking (section 6) are likewise delegated and reversible.

## 6. Sound

Open **Settings**, then scroll to **Sound**. (There is no separate toolbar button.)

- **Sound is off until you start it.** Press **Start sound** (browsers require a click). **Stop sound** releases it again. **Mute** is a tick box.
- **Levels:** Master, Music (bugle and drum signals), Effects, Voices.
- **When it is silent on purpose:** while time is paused, while you drag the scrubber (nothing from the future is played), and above 8x speed. Slow down to hear it. After a jump in time, sounds already in the air arrive on schedule. Sound travels at the speed of sound: a gun 2 km away is heard about 5.8 seconds after the flash at normal speed.
- **Marking of the sound.** The panel offers two options, always both:
  1. *PDF rule:* audio is labelled as modern reconstruction. A one-line badge, lower left above the dock, reads "Audio: modern reconstruction. No recording of 1863 exists." while sound is running, and each sound carries a tag.
  2. *Disclosure in the panel:* nothing is printed on the sound; it is disclosed in the panel list and the evidence overlay only.

  The list "What is in this build" is identical in both options: every sound family, whether it is a real recording, a reconstruction or synthesised, its tier, licence and gap. Only the badge and the tags change. Your pick is remembered in this browser only, and the note under the two options says whether the setting is your choice or the shipped default. **Shipped default in this build: option 1, the PDF rule** (the PDF governs; DEC-001 was settled by delegation on 4 December 2026 and is reversible by you). Modern recordings are never called period sound, and the tier marks on non-documented content stay. Disclosure in the panel alone is one choice away in the panel (or `?audioLabel=panel-only`).

## 7. What the marks mean

| Mark | Meaning |
|---|---|
| Documented (green circle) | a source that is not just a lead supports exactly this claim |
| Inferred (amber diamond) | reasoned from sources; not stated outright |
| Plausible-procedural (purple triangle) | filled in where the record is silent, and marked so |
| Open gap (red square) | no source found; shown as a gap, never hidden |

Worked examples from this build:

- **Arrival windows** come from the plan's arrival ledger. A regiment's own arrival inherits its division's or corps' window where the plan gives none, and is marked inferred.
- **Strengths.** Printed figures exist only for corps rows and a few brigades. Everything below is a procedural share, marked plausible-procedural. Strengths and casualties are ranges with a stated basis, never a single invented number.
- **Placement.** This build holds 832 units. 625 are drawn as moving units, each placed by a road of approach and a dated place; 184 are shown as formations; 23 are marked "Not on the field"; and 1, the 84th Pennsylvania with the supply train, is documented absent and neither drawn nor counted. At present every unit has a place, so the "Position not documented" strip and the open-gap list in Views stay empty; they list any unit that has none, and the count line on the clock face says how many. A unit enters along its road at its gate and marches in; its arrival is never a spawn.
- **Modelled approaches.** Some units' reports name no road. Their road is the one every documented sibling formation of the same corps names. Their cards say "Modelled approach" and list the siblings.
- **Casualties** appear on a unit's card under **Losses**: procedural shares of printed losses, placed only inside printed fight windows. Men who fall lie where they fell. No regimental casualty number exists in what has been read.
- **Structures** are drawn from the 1863 base-map layers: 30 fence and wall lines confirmed by the 1868-69 survey, 38 building footprints, 228 borough masses, 117 markers (poles) and 30 roads, lanes and rail lines. Works are rings at the places named; Views gives their count. Each has a card with its geometry source, error and tier. No footprint or dimension is invented. Earthworks are built on screen in their sourced window; walls that already existed (the Angle wall, for example) never get a construction animation.
- **Weather** follows the weather record loaded with the page, with the sky, clouds, mist, stars and wet ground derived from it. Readings are secondary sources (marked inferred); stars, cloud shape, mist and puddles are plausible-procedural. Where the record has nothing for a minute the chip says "No weather record" or "Sky not recorded".

![The field at 23:00 on Friday 3 July 1863. The picture is dim and bluish but not black. The clock face shows Night with the sun 25 degrees below the horizon and the moon 88 percent lit and 17 degrees up. The count line reads 174,706 figures and 625 units placed. The outline marks and the evidence legend stay on.](tutorial-shots/13-night.jpg)

![The field at 15:00 on Saturday 4 July 1863 under rain: a pale grey, misty view along a line of marks and guns, with faint rain streaks against a grey sky. The conditions chip reads Rain, heaviest from afternoon to night, and another gives about 72 degrees.](tutorial-shots/14-rain.jpg)

## 8. What is NOT in this build

Please read this section. The build is a staging copy for your test, and it has not been accepted.

**Nothing has been timed or seen on a real graphics card.** Everything was run in software rendering or in code tests. There is no real-GPU frame timing. The performance targets (smooth frames with every figure drawn at 1080p and 4K, phone budgets) are modelled on paper and unmeasured. Your first run on your own machine is the first real measurement.

**WebGPU has not been seen, so the page opens on WebGL2.** The weather and effects layers (sky, clouds, stars, mist, wet ground, smoke, flashes, dust, fires) are drawn only on WebGL2; on WebGPU their state is computed but nothing is drawn, and in the software test the WebGPU picture could not be captured, so nobody has looked at it. By a delegated decision (DD-27, reversible) the page therefore uses WebGL2 unless the address says `?api=webgpu` (or `?api=auto`). The About panel and, on WebGPU, a notice in its own box (always shown, at every window width, not part of the ribbon that shortens on narrower windows) say which renderer is running and that the weather and effects are not drawn on WebGPU.

**Smoke banks are a reconstruction.** In a sustained cannonade the smoke of many guns gathers into low banks that hang for minutes. The accounts read for this (22 quotations with their printed page are in the build's data) say that the smoke gathered and hung; no source held says how thick it was, how long it lasted or how high it rose, and six lookups for those figures found nothing. The banks are therefore a model: a share of each gun's smoke (0.6) is put into a low, slowly spreading deposit for each 32-metre cell of the ground and each 10 seconds, and the deposits of a battery that keeps firing add up. The same shots always give the same banks, whatever the frame rate, and the smoke of a shot is never more than its charge gives. Its eleven parameters are plausible-procedural; the gap is registered as FX-G17, and the row "Effects: smoke, flash, dust, fire" in the scene marks of the About drawer lists the effects gaps. The banks follow the gun shots, so they depend on when the guns fire: the conflict "the clock of the signal guns of the cannonade of 3 July" in Sources has two readings, about 1 p.m. and about 2 p.m., and a measurement in code (not seen on screen) found that with the page's opening view of it no battery is firing at 13:20 on 3 July, while with the 1 p.m. reading 19 batteries are; pick the reading in Sources to have guns, and so banks, at that minute. `?smokebank=off` takes the banks away for one visit (section 2). A real-graphics-card look at the banks, the smoke of musket volleys and the cannonade's wind speed are not done.

**The modded ACW meshes are not used.** Every soldier, officer, flag, gun and horse is a procedural figure. The mod's meshes carry base-game parts or have no ownership record, so none could be cleared. Only 24 texture sheets (Confederate shell-jacket colours) are cleared and held as lead swatches; the viewer does not use them by default. The rights rest on the mod author's verbal permission, with no written text on file. Pending: a short written statement from the author of which files are his own work.

**Figures:**
- Cross-fade between levels of detail is not done, so figures can pop at the hand-over distances.
- Material texture maps, body shape keys, flag pattern textures and hair alpha are not done. Flags are drawn in the mean colour of their pattern.
- The 140th New York, whose dress is disputed, is drawn in the generic infantry dress with the gap flag; neither reading is chosen.
- The rate of fire and the exact moment each soldier fires are not in the record. The viewer uses a stated tempo (20 to 30 seconds per round per man, guns 30 to 60 seconds). That is a choice, marked plausible-procedural.
- **Dress follows the day for the few units whose kit changes on a date.** A figure is dressed from its unit's kit manifest for the day the scene clock is on, and is re-dressed when the clock passes midnight into a day on which that manifest changes (for example the 5th Michigan Cavalry carries the default carbine on 2 July and the Spencer repeater from 3 July). Every other unit is dressed once. The kit dates are not widened, and the figure count and the tier marks do not change.
- The first-visit build of the figure table takes seconds and is not yet cached.

**Sound has not been heard by anyone.** The engine passes its tests, but no listening check has been done. No licensed recordings are loaded unless the panel list says "(loaded)". Most families are synthesised, and the panel says so. The sound data files (`app/data/audio3d`) and the animation data (`app/data/anim3d`) are in the zip: the packing tool now follows those loads, and a real run of the packed site (figures on, sound started, the scene run for some frames, the browser's request log compared with the zip) found no missing file. Please report what the "What is in this build" list shows.

**Places and units not in the picture:**
- In this build no unit is left without a place (see section 7). The count line on the clock face, the strip above the dock and the Units tab of Views show any unit that has none, as an open gap with its register entry.
- The 84th Pennsylvania is documented absent (with the supply train at Taneytown): not drawn and not counted.
- 12 place names printed in the ledger and 20 others are not in the repository's files (for example Moritz's Tavern, Goulden Road, Taneytown, Westminster) and stay unresolved. Seminary Ridge and Herr Ridge are proxies, marked.
- Works with no mapped line stay rings at the place named.

**Evidence status of the Official Records.** Volume 27 parts 1 to 3 are read. Five position ledgers (four from the Official Records, one from the state regimental volumes) hold 3,711 claims; only claims whose quote was re-checked against the text and whose fidelity check passed are used, and each card lists the report, printed page, quoted words, tier and checks. State regimental volumes (ledger E, 202 of those claims) are admitted by the same rules. Where reports disagree the card lists them without choosing. Not read: the Official Records Atlas is only partly read; Busey and Martin (print only) was not read, so there are no regimental casualty numbers; the hour-labelled sheets of the 1886 troop map are blocked (the originals' location is not established; a purchase of the reprint would be your decision). The Bachelder 1876 map day-positions place a unit for the day, with the time modelled. About 1,300 register entries are held, most of them evidence gaps; they are the honest list of what is missing.

**The timeline** rows are each "seeded, unverified" until checked against a primary source. Tier changes recorded for some rows are in the decision log.

**Smaller items:** the per-minute sky table ends on 6 July (the page computes the sun and moon beyond it); the ground is a reconstruction whose base is a 2022 photograph and present-day heights (section 1); the 1886 hourly sheets are missing; the final eight-clean-passes acceptance run has not been done on this build. **Epilogue scene, known defects and gaps:** the figures of the platform party are all drawn grey, whatever colour their kit says (register entry EG-1001); the scene is drawn on WebGL2 only (on WebGPU the panel says it is not drawn); the clock face says the army's July units are not drawn while a line of soldiers salutes the President, because the line is about the July units of the order of battle and the November escort and wounded-soldier group is a separate, marked reconstruction; no marshal or band is drawn, since no held source gives a count; the pictures of this guide are software-rendered.

## 9. Deploying by drag and drop to Netlify

Netlify screens change names from time to time. **Every Netlify label below is from memory and unverified. If a screen looks different, stop and ask.** Only you publish.

**Do not drop this zip onto your real site.** The theatre is a separate site and has not passed final acceptance.

1. In `deliver/`, find the newest `gettysburg-BT-staging-<id>.zip`; `<id>` is its 8-character build id. Its checksum file, `gettysburg-BT-staging-<id>.zip.sha256`, sits beside it and holds the SHA-256 of that zip. The id and the checksum change with every build, so this guide does not print them; use the ones in the file name and the `.sha256` file of the zip you are about to drop. To check on Windows, open a command window in `deliver` and run `certutil -hashfile gettysburg-BT-staging-<id>.zip SHA256` (with the real id in place of `<id>`); the result must equal the line in the `.sha256` file.
2. In Netlify, add a **new site by dropping a folder or zip**. Drop the zip, or the unzipped `dist` folder from `deliver/bt-staging`. Netlify gives a random `netlify.app` address.
3. Open it and follow the checklist in section 10.
4. Send the address back so the same checks can be run against it.
5. When done, delete the throwaway site. There is nothing to roll back, because your real site was never touched. (Your real site's undo, as in earlier guides, is Deploys, the deploy that begins `6abd6d62`, Publish deploy.)

What the zip contains: the page (`app/`), the renderers, the data it loads (history, structures, kit, environment, the figures' data, effects, sound and animation data) and `_headers` and `netlify.toml`. Left out: tests, screenshots, notes and tools. No headers for cross-origin isolation are needed. The site sends `X-Robots-Tag: noindex, nofollow` and a robots meta tag, so search engines ignore it, and `Referrer-Policy: no-referrer`. "Return to the map" goes to the staging root, not your main map.

## 10. What to test, and what you should see

Tick each line. If a result differs, note the line number, the date and time shown on the clock, and a screenshot.

**Start**

- [ ] The address opens the landing page: "Battle Theatre", the three facts (Ground, Figures, Time) and two buttons. *Expected: no error text.*
- [ ] The lower-left stamp shows the same id as the zip. *Expected: the 8-character id in the zip file name.*
- [ ] Press **Enter the Battle Theatre**. *Expected: a status line while loading, then the landscape with the top bar, clock face and dock. A first visit can take many seconds.*
- [ ] Open the browser's console (F12). *Expected: no red errors. Warnings about effects or sound not started are worth reporting.*

**Time**

- [ ] Press Space. *Expected: the clock runs; the readout changes; units move.*
- [ ] Drag the scrubber to the middle and release. *Expected: the date and time follow; the picture changes at once.*
- [ ] Press , then . *Expected: 10 minutes back, then forward.*
- [ ] Press **faster** until 60x. *Expected: speeds 2, 4, 8, 15, 30, 60; the faster button greys out at 60x; seconds disappear from the clock above 1x.*
- [ ] Press **Epilogue · 19 Nov 1863**. *Expected: Thursday 19 November 1863, 00:00, with "Local mean time · epilogue chapter" under the clock; the scrubber now spans 18 to 19 November; the "Latest event" line names the last epilogue row placed on the clock before that time (on this build: "18 Nov 23:00 · Lincoln goes to Seward, and the Glee Club serenades."); the conditions chip says "No weather record"; the count line reads "The army's July units are not drawn in the epilogue" (the armies had left in July and no held source puts them at Gettysburg in November; the November escort and wounded soldiers are drawn later in the day as a marked reconstruction). The button now reads "The campaign and battle"; press it to return to the night of 4 July. Before the clock face appears, a dark veil with a turning swirl covers the field for about 3.6 seconds (no swirl, only the captions, under Reduce motion) and says it is a presentation device and not history.*
- [ ] In the epilogue, open **More**, then **Epilogue scene, 19 Nov 1863**, and press **Go to the President's remarks**. *Expected: the clock moves to the time of the remarks; a crowd is drawn (15,000 figures at the opening view, each a person) around a platform; the note at the foot of the picture says RECONSTRUCTED, not documented and the figure; the sound delay line changes with **Front row** and **The stand from above**. Every source-conflict set in the panel shows a display start and none is a chosen default. Before 09:00 the note says that nobody is on the grounds.*
- [ ] Press ] repeatedly. *Expected: the clock jumps to successive timeline events.*

**Arrival rule**

- [ ] Scrub to 26 June. *Expected: only units whose arrival window has opened are counted; when none has arrived yet the count line reads "No placed unit is on the field at this time".*
- [ ] Open Events, pick a day, press a row. *Expected: the clock jumps and the selected event's details show.*
- [ ] Watch a unit arrive at 1x. *Expected: it enters along a road at the edge of the loaded ground and moves in; it does not appear in the middle.*

**Marks and cards**

- [ ] Press **Evidence** (or O). *Expected: outlines in four tier styles and a legend.*
- [ ] Click a unit. *Expected: a card with evidence, tier, strength, losses, figure manifest; the report, page and quoted words for units placed from the Official Records.*
- [ ] Click a structure. *Expected: a card with geometry source, error, tier and "Where the record disagrees"/"Open gaps" where they apply.*
- [ ] Views: toggle fences off. *Expected: the fence panels disappear; the card closes if it was a fence.*

**Sources**

- [ ] Open Sources. *Expected: "Search 68 conflicts" in the search box; the label reads "Delegated defaults (reversible by the owner)"; each of the 47 plan conflicts shows a tier mark and "Default chosen under delegated authority, reversible by the owner"; below the list come the timeline rows with competing values, the source catalog and the structure readings; "Back to the delegated defaults" is greyed.*
- [ ] Change one entry marked "Used in this preview". *Expected: the label reads "Custom: 1 choice differs from the delegated defaults"; the count of events refused by the arrival rule in About may change; the button becomes active.*
- [ ] Press **Switch to the PDF's recommended values**. *Expected: the entries read "PDF recommended, pending owner"; the label reads "PDF recommended values, pending owner".*
- [ ] Press **Back to the delegated defaults**. *Expected: back to the defaults.*

**Weather** (the default WebGL2 address; the About panel's Renderer row reads webgl2)

- [ ] Go to 3 July 13:30. *Expected: a sky chip with a cloud word from the weather record ("Mostly cloudy" on this build) and a chip that shows the temperature as "about" a figure (86 °F on this build).*
- [ ] Go to a night hour. *Expected: stars and a moon disc; the picture is dim but never black.*
- [ ] Settings: lower **Night floor** to its minimum. *Expected: darker, still not black.*
- [ ] Go to 4 July afternoon. *Expected: a rain or storm chip and rain streaks unless Reduce motion is on. (The timing of the 4 July rain is itself one of the conflicts in Sources, so the choice there moves it.)*
- [ ] Open the same time on the `?api=webgpu` address. *Expected, as stated in section 8: no weather or effects drawn, and a notice in its own box says so at every window width (the About panel says it too).*

**Sound**

- [ ] Settings, Sound: press **Start sound**, press Play near a battery on 3 July afternoon. *Expected: the state line says sound is running; guns are heard late in proportion to their distance.*
- [ ] Drag the scrubber. *Expected: silence while dragging.*
- [ ] Choose each marking option. *Expected: the badge appears on the default (the PDF rule) while sound is running; it is gone with "disclosure in the panel"; the list of sounds is the same.*
- [ ] Reload and open Settings. *Expected: your level, mute and marking choice are remembered; sound itself is off.*

**Settings and phone**

- [ ] Lower Resolution to 50 percent. *Expected: a coarser picture, smoother frames.*
- [ ] Save a view in Views, reload, open Saved. *Expected: it is still listed.*
- [ ] On a phone: *Expected: the touch pad flies, the drawers open and close, nothing covers the dock.*

**Performance (the first real measurement)**

- [ ] Fly low over a line of infantry on 1 or 3 July. *Expected: report how it feels (smooth, juddering) and the machine's graphics card. This is the number the build is missing.*

## 11. Privacy and credits

- **No accounts, no sign-in, no tracking.** The page loads only its own files and asks for no personal details; no call to another site is made by its code.
- **What stays in your browser:** saved views, and the sound levels, mute and marking choice. Nothing else is stored, and none of it leaves your browser.
- **The staging copy is not indexed** and carries no referrer. Delete the throwaway site when you are done.
- **Ground:** 2022 aerial photograph and the 3D Elevation Program elevation.
- **Maps and records:** the Hopkins 1858 map, the Warren 1868-69 survey, Bachelder's 1876 maps, and the Official Records, volume 27, with the printed page and quotation on each card. Every source is listed where it is used.
- **Sound recordings:** credits for any recording loaded appear in the Sound panel.
- **ACW mod:** if a cleared mod file is ever in use, the credit line "ACWII mod by ACW_Primergy and team (used with the author's permission)" appears once, with its tier mark. In this build the figures are procedural and the line should not show.
- **Product marking:** non-documented content carries its tier mark. There is no other label about how the content was prepared.

## 12. Where to find more

Plain-language notes sit beside the page in `docs/battle-theatre/app/`: `README.md` (what is real and what is not), `HISTORY-LAYER-NOTES.md` (every open gap), `CASUALTIES-NOTES.md`, `STRUCTURES-3D-NOTES.md`, and in `docs/` the `BROWSER-VERIFICATION-LIST-*` files, the lists of checks that still need a real graphics card or ears.
