# Emission factor sources

Used in `backend/emission_factors.json`. Unit: kg CO2e per kg garment (or fibre where stated).

| Material | Factor | Basis | Source |
|---|---|---|---|
| Cotton | 14.1 (range 14.1-32) | Garment, cradle-to-gate, China | S1 |
| Polyester | 19.6 (range 19.6-78.3) | Garment, cradle-to-gate; lower bound of literature range | S1 |
| Viscose | 20.7 | Garment, cradle-to-gate (18.9 reported after 1.8 embedded-carbon credit) | S1 |
| Wool | 20.79 | Fibre production only | S2 |
| Nylon | 8.07 | Fibre production only | S2 |
| Acrylic | 7.577 | Fibre production only | S2 |
| Silk | 2.031 | Fibre production only | S2 |
| Linen (flax) | 0.335 | Fibre production only | S2 |

- **S1** Forfora N. et al. (2026), *A Comparative Life Cycle Assessment of T-Shirt Production Using Viscose, Lyocell, Cotton, and Polyester*, Sustainability 18(8):4070. https://doi.org/10.3390/su18084070
- **S2** Moazzem S. et al. (2018), *Carbon footprint assessment of textile products*, J. Fiber Bioeng. Inform. 11(1):1-14, Table 1. https://doc.global-sci.org/uploads/Issue/JFBI/v11n1/111_1.pdf

## Caveats (be upfront about these in viva/interviews)
- Fibre-only factors (wool, nylon, acrylic, silk, linen) **understate** garment footprints and are not comparable with the garment-level ones. The app flags them.
- Polyester has a very wide literature range (19.6-78.3); the lower bound is used as the central value.
- Values are for one production scenario (China energy mix), exclude use phase and end-of-life.
- Please open the papers and re-check the numbers yourself before citing them in a report.
