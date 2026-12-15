# Ontology changelog

One entry per version: what changed, why, and what it was designed from. A version a run used is never edited.

## v1 (2026-12-15)

Designed from: the corpus text (63 laws and decrees, 8,250 articles) and the step 5 triage of dev questions
(`report/PROCESS.md` §5). No test question or test result was read.

- **Classes (2):** `Law` (every source file; also laws named in 「」), `Article` (조, one page of the corpus).
- **Relations (5):** `contains` (Law → Article), `refers_to`, `applies` (…을 준용), `overrides` (…에도 불구하고), all
  Article → Article, and `cites` (Article → Law).
- **Why only these:** triage names one graph-addressable bucket, "link not followed" (4 dev questions), and all four
  links are article-to-article citations. Defined terms were left out: no dev failure needs a definition link, and a
  term such as "사업" would join articles of unrelated laws. Actors, duties and penalties need a model to extract;
  they belong to the extraction cards.
- **Short names:** 법 / 영 in a decree or rule stand for the parent law / decree that the text defines
  ((이하 "법"이라 한다); 19 definitions). Without this, 법 제19조 in a decree would be read as the decree's own 제19조.

Checked offline before any run (no model, no question read):
- The header pattern finds exactly one header on each of the 8,250 pages, with the number in `corpus/page_map.tsv`.
- 11,272 article-to-article edges; 7,127 point to an article in the corpus, 422 of them in another law. 2,940 articles
  (36%) have no article-to-article edge, and the median article has one.
- A seeded sample of 60 edges with a target in the corpus, read with their text by Claude (not by a second person):
  no clearly wrong edge found. This is not the labeled graph audit set of `docs/ONTOLOGY.md` §9.

Known limits:
- 139 edges point to an article number that their own law does not have: citations of another law whose name comes too
  far before the number. Some such citations will also hit an existing number and be wrong without a trace.
- Dropped, not guessed: 같은 법 제N조 (294 matches), 같은 영 제N조 (42), 전조 (201), 같은 조.
- Ranges (442 matches of 부터 / 내지) link only the two ends; a list after a named law links only its first article.
