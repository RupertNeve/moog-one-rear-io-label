# Moog One Rear I/O Label: Community Recreation

A printable strip that sits on top of the Moog One's rear rail. It shows which
jack is directly below each label, so you can patch without leaning over the
back of the synth. It recreates the layout of the rear-panel label that some
retailers included with early Moog One units, which is no longer available.

This is a community project. It is not affiliated with or endorsed by Moog
Music or any retailer.

![preview](output/preview.png)

## Files (in `output/`)

| File | Use |
|---|---|
| `moog-one-rear-io-label_letter.pdf` | Home printing on US Letter. The label is split into 5 pieces on one page. Page 1 is the standard dark version; page 2 is the ink-saver version. |
| `moog-one-rear-io-label_a4.pdf` | Same as above, on A4 (4 pieces). |
| `moog-one-rear-io-label_full-size.pdf` | One-piece strip with crop marks and 2 mm bleed, for a print shop or a wide-format printer. Page 1 is dark; page 2 is ink-saver. |
| `moog-one-rear-io-label.svg` | Editable vector file, exact size, all text converted to outlines. Works in Inkscape, Illustrator, Cricut/Silhouette software, etc. |
| `moog-one-rear-io-label_ink-saver.svg` | Same, black on white. |
| `preview.png` | Image for posting. |

## Printing and installing

1. Print at **100% / Actual Size**. Don't use "Fit to page". Before you cut,
   check that the square on the page measures exactly 1 inch.
2. Matte sticker paper or vinyl works best. You can also print on cardstock and
   use thin double-sided tape.
3. Cut on the crop marks. For the tiled versions, butt the pieces together
   in numbered order, left to right. Every join falls in blank space between jack groups.
4. The label reads correctly from the player's seat, with **POWER on the left**.
   Lay it on top of the rear rail and line the labels up over their jacks. The
   MAIN OUT and PEDALS labels are good checkpoints at each end.

## Layout

The order from left to right, as seen from the playing position, is:

POWER · ON/OFF · MAIN OUT (MAIN R, MAIN L) · SUB OUT (SUB R, SUB L) ·
INSERT (4, 3, 2, 1) · EXT INPUT (LINE, XLR, TRIM) · CV OUT (4, 3, 2, 1) ·
CV IN (2, 1) · MIDI (OUT, THRU, IN) · COMM (USB, DRIVE, LAN) ·
PEDALS (EXP 2, EXP 1, SUST)

Label size: **29.24 × 0.45 in (742.7 × 11.4 mm)**. The original label is
0.485 in tall; this version trims the empty band along the top (rear) edge.
The text and positions are unchanged.

Each label's center, measured from the left (POWER) end of the strip:

| Group | Label | in | mm |
|---|---|---:|---:|
| | POWER | 2.14 | 54.3 |
| | ON/OFF | 3.27 | 83.1 |
| MAIN OUT | MAIN R | 4.26 | 108.1 |
| | MAIN L | 5.03 | 127.7 |
| SUB OUT | SUB R | 6.02 | 153.0 |
| | SUB L | 6.83 | 173.4 |
| INSERT | 4 | 7.99 | 202.8 |
| | 3 | 8.85 | 224.7 |
| | 2 | 9.71 | 246.6 |
| | 1 | 10.57 | 268.5 |
| EXT INPUT | LINE | 11.73 | 298.0 |
| | XLR | 12.62 | 320.4 |
| | TRIM | 13.50 | 342.9 |
| CV OUT | 4 | 14.53 | 369.0 |
| | 3 | 15.32 | 389.1 |
| | 2 | 16.11 | 409.1 |
| | 1 | 16.90 | 429.2 |
| CV IN | 2 | 17.89 | 454.4 |
| | 1 | 18.68 | 474.6 |
| MIDI | OUT | 20.14 | 511.4 |
| | THRU | 21.12 | 536.5 |
| | IN | 22.11 | 561.5 |
| COMM | USB | 23.38 | 593.8 |
| | DRIVE | 24.24 | 615.8 |
| | LAN | 25.11 | 637.7 |
| PEDALS | EXP 2 | 26.59 | 675.3 |
| | EXP 1 | 27.39 | 695.6 |
| | SUST | 28.18 | 715.9 |

## How it was made

The layout was measured from an original label installed on a Moog One, with
a tape measure laid along its full length. Close-up photos were taken every
8–10 inches. Each label, bracket line, and end of the strip was read against
the nearest inch marks in the photo. Where photos overlapped, the readings
were averaged. Labels within each group were then evened out to equal spacing.
Two checks suggest the readings are accurate to roughly ±1/16 in: every
bracket comes out centered on its own labels, and the left end measured
directly agrees with the left end worked out from an earlier close-up.

## Rebuilding / adjusting

`build/make_decal.py` generates every file in `output/`. To rescale the whole
layout (for example, if your own measurement of an original label differs),
pass a new length:

```
pip install fonttools reportlab pypdf
python3 build/make_decal.py                       # defaults: --length-in 29.24 --height-in 0.45
```

## License

The label artwork and the build script are licensed under
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)
(see `LICENSE`). You're free to print, modify and share them, including
commercially, as long as you credit this repository.

Font: [Jost](https://github.com/indestructible-type/Jost) by Owen Earl,
SIL Open Font License 1.1 (`build/fonts/OFL.txt`). The text in the label files
is converted to outlines, so the font doesn't need to be installed to print them.

Moog and Moog One are trademarks of Moog Music Inc. They are used here only to
identify the instrument this label fits.
