---
type: "guide"
cat: "noun"
tags:
  - guide
  - sources
cssclasses:
  - g-noun
verified: "no"
---

# Pinagmulan

> [!info] Pinagmulan · where everything comes from
> *Pinagmulan* means "source, origin" (root *mula*, from). This note lists every outside source the vault and the app use, what each one gives, and on what terms. The app keeps working with no internet: data is bundled, and the rest are "Learn more" links that open only when you tap them.

## How the sources fit together

1. **Bundled** (inside the app, works offline and behind any VPN): place codes, barangay outlines, province shapes, fonts, the sentence bank, recorded audio.
2. **Linked** (a "Learn more ↗" row on words, loci, pook, places and history notes): Wiktionary, Wikipedia, the KWF Diksiyonaryo, Tatoeba.
3. **Shelved** (free books and laws to read online, listed below): Project Gutenberg's Tagalog books and Philippine statutes.

The **PSGC code** (ten digits from the Philippine Statistics Authority) is the key that joins the place data: every [[Mga Pook|pook]] note carries one in `psgc:`, and the barangay outlines on the map carry the same code, so a pook glows gold on its real barangay.

## Bundled in the app

| Source | What it gives | Terms | Where in the app |
|---|---|---|---|
| PSA PSGC, 3rd quarter 2026 (via the `barangay` package on PyPI) | Region, province, town and barangay names with codes | Government work: no copyright in the Philippines (RA 8293 §176); credit PSA | `psgc:` in pook notes, `_data/psgc/loci-barangays.tsv` |
| Barangay outlines, PSA and NAMRIA 2023 (via barangay-boundaries-repository v2026.4.13.0, from the OCHA/HDX boundaries) | The shape of every barangay in the 20 towns of the palace (simplified to about 500 m, so small city barangays look like rough shapes) | CC BY-IGO 3.0: free to share, credit PSA, NAMRIA and OCHA | Mapa: zoom in past level 11 |
| Natural Earth 1:10m admin-1 | Province shapes for the whole map | Public domain | Mapa |
| Leaflet 1.9.4 | The map engine (kept in the app, no CDN) | BSD 2-clause | Mapa |
| Noto Sans Tagalog, Hanunoo, Buhid, Tagbanwa | Baybayin and the other Philippine scripts | SIL Open Font License ⚠️ (not checked file by file) | Every page, Baybayin room |
| Tatoeba, export of 2021-03-26 (GitHub mirror JohnAllen/tato) | 9,030 Tagalog–English sentence pairs | CC BY 2.0 FR: credit Tatoeba and the sentence number | [[Sentence Bank]], drills; each sentence links to its Tatoeba page |
| edge-tts voices fil-PH Blessica and Angelo (made on your PC by `make_audio.bat`) | Recorded words, forms and sentences | Personal study use only ⚠️ (unofficial Microsoft voice service) | Every 🔈 button that finds a clip |

## Linked, opens online

- **Wiktionary** (CC BY-SA): every single-word Tagalog note links to its Tagalog entry; Bisaya and Kapampangan words link to a Wiktionary search.
- **KWF Diksiyonaryo ng Wikang Filipino** ([kwfdiksiyonaryo.ph](https://kwfdiksiyonaryo.ph/)): the official dictionary, with stress marks. No open data or licence, so it stays a link. Check stress there when a word sounds wrong (*ala* or *aala*).
- **Wikipedia**: each locus links to its article; pook, places, history, diplomacy, culture and concept notes link to a Wikipedia search.
- **Tatoeba** ([tatoeba.org](https://tatoeba.org/)): the sentence numbers in the bank.
- **Your own links**: any note can add a line `learn:: [label](https://...)` and the app shows it.

## A shelf of free Tagalog books

Project Gutenberg has about 60 Tagalog books, almost all from 1880 to 1925, in old spelling. They are public domain in the United States. Numbers come from the research report and were not opened one by one ⚠️.

- [Florante at Laura](https://www.gutenberg.org/ebooks/15845) · Francisco Balagtas
- [Urbana at Feliza](https://www.gutenberg.org/ebooks/15980) · Modesto de Castro
- [Noli Me Tangere, in Tagalog](https://www.gutenberg.org/ebooks/20228) · José Rizal, translated by Pascual Poblete (ties to [[Jose Rizal]] and [[Laguna]])
- [Panukala sa Pagkakana nang Repúblika](https://www.gutenberg.org/ebooks/14982) · Apolinario Mabini
- [Ang Katipunan](https://www.gutenberg.org/ebooks/14205) (ties to [[Katipunan]])
- [Kartilyang Makabayan](https://www.gutenberg.org/ebooks/14822) · Hermenegildo Cruz
- [Ang mga Anak Dalita](https://www.gutenberg.org/ebooks/18888) · Patricio Mariano
- [Balarilang Tagalog](https://www.gutenberg.org/ebooks/45007) · Paglinawan (an old grammar to compare with [[Grammar Map]])
- [All Tagalog books on Project Gutenberg](https://www.gutenberg.org/browse/languages/tl)

## Laws, free to read

Philippine laws carry no copyright. Lawphil keeps them at one address pattern: `lawphil.net/statutes/repacts/ra{year}/ra_{number}_{year}.html`.

- [RA 7636 (1992)](https://lawphil.net/statutes/repacts/ra1992/ra_7636_1992.html): repealed the Anti-Subversion Act, a step on the road to talks (see [[Usapang pangkapayapaan]]).
- [RA 3844 (1963)](https://lawphil.net/statutes/repacts/ra1963/ra_3844_1963.html): the Agricultural Land Reform Code (see [[Agricultural Land Reform Code]]). Address made from the pattern ⚠️.

## Keeping it fresh

- `tools/fetch_sources.py` downloads the PSGC list and the barangay outlines again, cuts them to the palace towns and rewrites the map file and the table. Run it on a computer that reaches github.com and pypi.org, then run the build.
- PSGC changes every quarter and Tatoeba every week, so a refresh now and then keeps names and codes current.
- Not used, on purpose: OpenStreetMap tiles, Google voices, GADM shapes (no sharing allowed), and any source that blocks reuse.

## Related

- see-also:: [[Aklatan]] · [[Mga Pook]] · [[Places within places]] · [[Sentence Bank]]

Every source here was made by someone who shared it. Credit them, and pass the gift on: *kapayapaan*.
