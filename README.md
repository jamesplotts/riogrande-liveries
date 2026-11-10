# Rio Grande Liveries

Denver & Rio Grande Western paint schemes for Railroader 0.6, picked from the **Paint Scheme** list in a car's Customize window:

- **Rio Grande**: black, yellow lettering, the flying Rio Grande.
- **Rio Grande - Moffat Tunnel Route**: boxcar red, white lettering, the Moffat Tunnel Route herald.
- **Rio Grande - Royal Gorge Route**: aspen gold with a silver roof, three black stripes along the waist, the Royal Gorge Route herald.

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
