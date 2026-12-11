# Rio Grande Liveries

**Download:** [railroadermods.com/mod/riogrande-liveries](https://railroadermods.com/mod/riogrande-liveries) (virus-scanned releases), or install and keep it updated with the [Switchyard mod manager](https://github.com/jamesplotts/switchyard).

Mod Catalog: https://jamesplotts.github.io/railroader-mods/#mod=riogrande-liveries

Download it from the [Releases](https://github.com/jamesplotts/riogrande-liveries/releases) page.

Denver & Rio Grande Western paint schemes for Railroader 0.6, picked from the **Paint Scheme** list in a car's Customize window:

- **Rio Grande 1926 Scenic Line**: boxcar red, the Royal Gorge Route herald stencilled in white.
- **Rio Grande 1926 Scenic Line (painted herald)**: the same, with the herald painted blue, red and white.
- **Rio Grande 1936 Royal Gorge & Moffat Tunnel**: boxcar red, the 1936 herald naming both routes.
- **Rio Grande 1939 Flying**: boxcar red, the leaning "flying" Rio Grande in white.
- **Rio Grande 1948 Main Line**: aspen gold with a silver roof, three black waist stripes, the Main Line Thru the Rockies emblem.
- **Rio Grande 1967 Action Road**: orange, the "the ACTION road" herald in black.
- **Rio Grande 1939 Flying (Black)**: black, the flying Rio Grande in gold.
- **Rio Grande Action Road (Covered Hopper)**: light gray, black lettering, the Rio Grande wordmark over "the ACTION road", as on the ACF covered hoppers (2-bay covered hopper only).
- **Rio Grande Caboose (Red)**: caboose red, the flying Rio Grande in white where the railroad name goes (all four cabooses).
- **Rio Grande Main Line Caboose**: aspen gold, four black stripes along the sides and the flying Rio Grande in black (all four cabooses).
- **Rio Grande Tank Car (Black)**: black tank, white lettering, the flying Rio Grande on the tank (the three tank cars).

Locomotives (the F7A and F7B unless named):

- **Rio Grande Prototype**: black and orange, after Broadway Limited's D&RGW F7A 5561 and its B unit: orange stripes along the sides, an orange nose and cab with black wings around the number boxes and black whiskers, and "Rio Grande" in black over the stripes on the A unit.
- **Rio Grande Prospector**: aspen gold, silver roof and lower sides, black grilles, four black lines that curve down the nose to meet in Vs on its centreline, "Rio Grande" in black behind the cab and on the nose, an orange pilot; after a photo of 5521 at Glenwood Springs.
- **Rio Grande Single Stripe**: the later look, as on 5544 and its B units: aspen gold over silver split by one black stripe that runs down the nose to a V on its centreline, black roof, a silver panel on top of the nose, black grilles, a "Rio Grande" in black behind the cab, in a gold panel that breaks the stripe over a thin black line, and on the nose, a gold pilot, black underframe, fuel tanks and trucks.
- **Rio Grande Black and Orange** (GP9 and SD7): the road switchers' first scheme. Black, with three orange stripes split by thin black lines and an orange stripe along the hood's foot, two thin orange lines higher up, "Rio Grande" in black on an orange panel on the long hood, an orange short hood front that the black wraps on to in rounded ends, the same on the long hood's end, and orange end plates; after photos of GP9 5901 at Denver (1959) and Salt Lake City (1961) on drgw.net. Made for the high short hood.
- **Rio Grande** (passenger cars and the baggage car): body #361C24, black roof, "DENVER & RIO GRANDE WESTERN" and the car number in white extended Roman letters, after the "Pagosa" combine model on Cults3D. The 1915 steel coach's roof is painted black; the wood and Pullman cars' roofs are black already.
- **Rio Grande Switcher** (SW1): the Rio Grande's switcher scheme. Black, with Aspen Gold diagonal stripes wrapping the hood's front corners and the cab's rear corners, a gold frame sill, the flying "Rio Grande" in gold on the hood, "D&RGW" under the cab number and the number low on the front. The Rio Grande had no SW1s; this follows its NW2 100 (the same body with a bigger engine) in a 1963 photo by Wil Hata on RRPictureArchives.net.
- **Rio Grande Gold and Silver**: aspen gold, silver roof, four black stripes at the waist wrapping around the nose, the flying Rio Grande in black.

Each colour (body, roof, lettering, herald, stripes) can still be changed in the Customize window.

Every scheme is offered on every boxcar in the game (the 1937 AAR 40ft, 50ft steel, 42ft AAR steel frame, 41ft USRA steel, 41ft ribbed, 35ft wooden and the Southern 36ft). The two flying Rio Grande schemes are also offered on the gondolas and open and covered hoppers. The tank cars and cabooses have their own schemes. The locomotive schemes are listed above. Steam locomotives and tenders are still to come.

The Rio Grande's own cars (the 1937 stock car and the 1939-40 double deck stock car) are in the separate **Rio Grande Rolling Stock** mod.

## Install

Needs Preferences > Features > Experimental > *Allow Unsafe DLL Mods* (the mod carries a small DLL that loads the herald pictures). Unzip into `Documents/Railroader/Mods`, restart, and enable *Rio Grande Liveries* under Mods.

## How it works

- `Definitions.json`: the paint schemes.
- `Scripts/Data.rl` + `Data/*.json`: add empty herald and stripe decals to each car. They show nothing under any other scheme. `tools/placements.py` lays them out from side views of the game's own car models (`tools/sideview.py`).
- `Images/`: the heralds and stripes, drawn white so each scheme tints them (`tools/heralds.py` draws them).
- `RioGrande.dll`: the game only loads decal pictures from Unity asset bundles, so this hands it the PNGs instead.

## Sources

Each herald is rebuilt from a real reference, not copied:

- **1926 Royal Gorge Route / Scenic Line**: rebuilt to Robert L. Hundman's scale drawing in *Mainline Modeler*, May 1985 ("A Denver & Rio Grande Western Caboose", John Maxwell), whose drawings may be copied for non-commercial use. Painted colours from restored equipment.
- **1936 Royal Gorge / Moffat Tunnel**: laid out from a 1943 photo of a stencilled boxcar (Library of Congress via Wikimedia Commons, public domain).
- **1939 flying Rio Grande**: traced from a photo of D&RGW 499's tender (Wikimedia Commons, CC BY 2.0).
- **1948 Main Line Thru the Rockies**: laid out from Athearn's Genesis model of caboose 01500, with the flying Rio Grande above.
- **1967 the Action Road**: the flying Rio Grande over the slogan; the frame follows photos of stencilled cabooses (Wikimedia Commons).
- Herald history: Rio Grande Modeling & Historical Society, *D&RGW Heralds and Slogans*.

Fonts: Libre Franklin and Oswald (SIL Open Font License) in `tools/fonts`.
`tools/heralds.py` draws the badges; `tools/lift.py` and `tools/trace.py` lift lettering from photos.
