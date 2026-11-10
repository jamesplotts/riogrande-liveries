# Rio Grande Liveries

Denver & Rio Grande Western paint schemes for Railroader 0.6, picked from the **Paint Scheme** list in a car's Customize window:

- **Rio Grande 1926 Scenic Line**: boxcar red, the tricolor Royal Gorge Route herald.
- **Rio Grande 1936 Royal Gorge & Moffat Tunnel**: boxcar red, the 1936 herald naming both routes.
- **Rio Grande 1939 Flying**: boxcar red, the leaning "flying" Rio Grande in white.
- **Rio Grande 1948 Main Line**: aspen gold with a silver roof, three black waist stripes, the Main Line Thru the Rockies emblem.
- **Rio Grande 1967 Action Road**: orange, the "the ACTION road" herald in black.
- **Rio Grande Speed Lettering**: black, the big-G Rio Grande in gold.

Each colour (body, roof, lettering, herald, stripes) can still be changed in the Customize window.

**This is a test release: only the 1937 AAR 40ft boxcar so far.**

## Install

Needs Preferences > Features > Experimental > *Allow Unsafe DLL Mods* (the mod carries a small DLL that loads the herald pictures). Unzip into `Documents/Railroader/Mods`, restart, and enable *Rio Grande Liveries* under Mods.

## How it works

- `Definitions.json`: the paint schemes.
- `Scripts/Data.rl` + `Data/*.json`: add empty herald and stripe decals to each car. They show nothing under any other scheme.
- `Images/`: the heralds and stripes, drawn white so each scheme tints them (`tools/art.py` draws them).
- `RioGrande.dll`: the game only loads decal pictures from Unity asset bundles, so this hands it the PNGs instead.

The heralds are original drawings in the spirit of the D&RGW's, not copies.

## Sources

The 1939 flying Rio Grande is lifted from a photo of D&RGW 499's tender and redrawn as clean outlines (`tools/lift.py`, `tools/trace.py`): "Denver & Rio Grande Western Railroad - 499 steam locomotive's tender", Wikimedia Commons, CC BY 2.0. Herald history: Rio Grande Modeling & Historical Society, *D&RGW Heralds and Slogans*.
