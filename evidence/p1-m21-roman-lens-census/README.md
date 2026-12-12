# p1-m21-roman-lens-census: VOID (usability rule), 12 Dec 2026

The card says: VOID (not killed) "if the images fail usability checks (median stellar FWHM above 0.3 arcsec in F146, or median position residual against Gaia DR4 above 0.1 arcsec after a local fit)".

Measured stellar FWHM in the programme 1054 F146 frames (STScI Dataset J), from the Mission 21 image-subtraction run of 10 Dec 2026 (run 48512480833):
| Epoch | Date | Images | Median FWHM | At 0.11 arcsec/px |
|---|---|---|---|---|
| 1 | 15 Sep 2026 | 39 | 3.86 px | 0.42 arcsec |
| 2 | 29-30 Sep 2026 | 41 | 4.28 px | 0.47 arcsec |

Both epochs are above 0.3 arcsec, so the card is VOID.
- Method: per image, the median second-moment FWHM of up to 60 bright, unsaturated stars (S/N > 30, brightest 10% dropped) in 11x11 px stamps. The stamp cuts the PSF wings, so these values are lower limits. Epoch-1 stars are also trailed (the epoch was unguided), which a round FWHM understates.
- Per-image values: f146_fwhm_per_image.csv. The measuring code is in the Mission 21 pipeline repository (private: roman-day-one, microlens/m10lib.py fwhm_estimate).
- STScI's curated list says both epochs were taken before the first focus adjustment, epoch 1 unguided, epoch 2 with 0.1 Hz jitter.
- The method proof (G0.3) also failed on these frames four ways on 10 Dec 2026 and the mission stopped under its pre-registered rule; that result is not what voids the card.

The dependent cards p1-m21-roman-lens-rate-tension and p1-m21-roman-lens-rate-vs-synthpop are VOID by their own rule ("VOID if that card is killed or void").
