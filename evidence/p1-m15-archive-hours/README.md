# Evidence for p1-m15-archive-hours (Mission 15 "Webb Rocks" archive census)

Run 8 Dec 2026 (~03:12 UTC) by a Sonnet census agent; spot-checked by the lead (totals reproduce from archive_census.csv).
- Rule applied exactly as on the card (stricter readings logged in query_log.txt / analysis_output.txt).
- Result: 7.62 h of qualifying exposure (2 visits, programme 3730, HD 260655, F1500W, SUB64) vs the 20 h pass mark -> KILLED.
- Pipeline check: TRAPPIST-1 F1500W public hours 93.63 h vs Burdanov et al. 93.5 h.
- Looser readings (not the registered test): parallels 11.30 h; plus 4QPM 20.21 h; |beta| <= 15 deg 19.19 h; |beta| <= 20 deg 79.57 h.
- All qualifying hours are SUB64 (about 0.014 arcmin^2); field-area-weighted yield is well under 1% of the TRAPPIST-1 data set.
- Large raw MAST pulls are not committed; their SHA-256 sums are in raw_sha256.txt.
