# Ontology changelog

One entry per version: what changed, why, and what it was designed from. A version a run used is never edited.

## v4 (2026-12-17, for the rules builder; no evaluated run yet)

v1 with most of the links v1's "Known limits" list as missing. Written from the corpus text; no question or result was
used to choose a pattern. (The missing lists were noticed again while writing new questions from the statutes.)

- **Added:** `more` (every article of a list after a named law: 「민사집행법」 제83조, 제94조 및 제95조), `through` (the
  articles inside a range, in this law or another), `targets: all` (준용 and 에도 불구하고 reach the whole list), a fixed
  short name (법 in 대기환경보전법 시행령), and v3's header pattern. These keys are new in `graphrag_ko.ontology`.
- **Effect:** article links inside the corpus 7,038 -> 8,712; to another law 416 -> 919. Seven v1 links are gone: decree
  articles read as the decree's own that belong to the parent law. 32 new links read with their evidence: none wrong.
- **Dev, retrieval only (98 answerable questions):** unchanged. 7 + 3: recall 0.896, all articles found in 78; 10 + 3: 0.923, 84
  (k 10: 0.905, 79; k 13: 0.937, 84). Offline check outside labkit, not a card.
- **Known limits:** 같은 법 제N조, 전조 and 같은 조 are still dropped. A wide range links every article in it (at most 82).

## v3 (2026-12-16, used by the second extraction pilot)

For the second extraction pilot (`report/PILOT_EXTRACT.md` §7.3). Classes, relations and descriptions are v2's; the text
the model gets is identical.

- **Added:** `subparts` on `Article`. A name the model ends with a paragraph or item (형법 제10조제1항) is the article's
  node (형법 제10조), as in the rules graph. In the first pilot 20 of 218 relations named a paragraph and would have
  split the article into several nodes.

## v2 (2026-12-15, used by the first extraction pilot)

For the extraction cards (H4). v1 plus what a pattern cannot find. Designed by hand from the corpus text and the step 5
triage of dev questions; no test question or test result was read.

- **Added classes:** `Matter` (what an article regulates or punishes, as a full noun phrase), `Term` (a term the article
  defines).
- **Added relations:** `regulates`, `penalizes` (Article → Matter), `defines` (Article → Term). Two articles meet in a
  shared matter: the one that sets a duty and the one that punishes breaking it, a pair that dev failures often need.
- **Left out:** actors (장관, 법원, 사업자 appear in too many articles to join the right ones) and penalties, amounts and
  periods (equal amounts would join unrelated laws).
- **Dropped from v1:** `cites` (Article → Law). Graph expansion leaves out law nodes, so nothing reads it; it would cost
  output and, being easy to extract, raise the measured precision.
- **Narrowed before first use (2026-12-15, owner, after counting the corpus text):** one citation gives one relation, and
  `applies` needs the word 준용 (제N조를 적용한다, about 90 places, and 적용하지 아니한다, about 130, are `refers_to`);
  `regulates` is the article's main matter, at most 2 per passage, because "any condition or effect" is true of nearly
  every sentence; phrases such as "대통령령으로 정하는 경우" are not terms (the most often "defined" phrase, in 26
  articles; it would join unrelated decrees).
- **Why `penalizes`:** 240 of 493 chunks that set a penalty cite no article number, so a reference cannot join them to the duty.
- **Known limits:** `defines` joins only articles that define the same term, not the articles that use it. `regulates` and
  `penalizes` join two articles only if the matter gets the same name in both (개설신고 against 신고를 하지 아니한 자 does not).
- **Every relation starts at an article**, as the file format requires. A relation between two matters cannot be written.
- **Header pattern:** chapter headings on their own lines before a header now belong to the article below them. In v1
  they belonged to the article above (see v1's limits). Checked: each chunk's article label equals
  `corpus/page_map.tsv` for all but 2 of 12,954 chunks (민법 898조 and 905조, which also name the article before).
- The patterns of `Matter` and `Term` only satisfy the format; the extraction builder takes these from the model.
- `docs/ONTOLOGY.md` and `report/PLAN.md` call an LLM-induced ontology "v2". If one is made, it takes the next number.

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
- 대기환경보전법 시행령 does not define the short name 법, so its 277 references to the parent law (법 제N조) are dropped.
  Found after card 005.
- 82 articles also hold the first chunk of the next article, where a chapter heading stands on its own line above it.
  Found after card 005.
- Dropped, not guessed: 같은 법 제N조 (294 matches), 같은 영 제N조 (42), 전조 (201), 같은 조.
- Ranges (442 matches of 부터 / 내지) link only the two ends; a list after a named law links only its first article.
