# Box stickers: BlueBytes Bedrock V1

Stickers that cover the printed ink on reused 3D-filament boxes.

Avery 18126 (two 8.5" x 5.5" labels per Letter sheet). One sheet covers one box.

| Piece | Size (in) | Where on sheet |
|---|---|---|
| Back main | 6.75 x 5.5 | top label |
| Eco side | 6.1875 x 1.75 (rotated) | top label, running down to the top of the seal (crosses the label join) |
| Top | 7.0625 x 2.0625 | bottom label |
| QR side | 7.0625 x 2.0625 (same as the top) | bottom label |
| Front | 2.0625 x 1.4375 (rotated) | bottom label, bottom right corner |
| Seal | 2.75 x 1.4375 (rotated), wraps from the back over the top | bottom label, right edge |
| Back strip | 6.75 x 1.375 (0.75 back-plate extension + 0.625 band) | bottom label, right under the back main |

## Run
```
pip install -r requirements.txt
python bluebytes_art.py                       # Arctic White -> output/bluebytes-bedrock-v1-stickers-arctic-white.pdf
python bluebytes_art.py --color velvet-pink  # Velvet Pink  -> output/bluebytes-bedrock-v1-stickers-velvet-pink.pdf
python cut_layout.py      # blank cut lines only
```
Print at 100% / Actual size. The back uses `images/bedrock_riser_bw.png` and `images/bedrock_stack_30_bw.png` from this repo.
`output/filament-box-cut-sheets-halflabels.pdf` is the older 3-label layout for a 7" x 7" back.
