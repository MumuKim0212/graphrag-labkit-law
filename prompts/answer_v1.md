<!--
answer_v1: the answer prompt of `hybrid`, `graph`, `hybrid-neighbors` and `decompose` (src/graphrag_ko/system.py).
Started from the template's version (rag-labkit-ko prompts/answer_v1.md, commit 49240fd) and adapted to Korean statutes
on 2026-12-15, before any run (step 1, docs/WORKFLOW.md): statute wording instead of "customer" and "product,
account"; a passage of another law does not answer for the law asked about (the template's "another product, account
or document"); up to about four sentences, because reference answers of questions that need several provisions run to
three or four sentences (a form rule: the length of the golden reference answers was looked at, their content was
not); name the law and article when the passage shows it.
Deliberately NOT here: rules about provisions that only refer a matter to a decree or rule, about deleted articles,
and about enforcement decrees being other documents. Those are what the self-written unanswerable questions
(golden/unanswerable.jsonl) probe, and the same author wrote both, so a rule would be tuned to the questions (the test
half included). If dev results show the baseline answering such questions, that is a step 5 triage finding and a
later card (answer_v2.md), decided on dev (report/PROCESS.md §1.3). Frozen from the
first run that uses it: a change is a new file (answer_v2.md) referenced from a variant config.
Format (graphrag_ko.promptfile): everything up to the line "=== USER ===" is the system instruction; the rest is the
user message. This comment is not sent.
Placeholders, both required and filled by src/graphrag_ko/system.py: {question}, {context} (the retrieved chunks,
numbered [1]..[k], each headed by its law and page; here a page is one article, and its number is the article's
position in the law, not the article number).
Reply: a JSON object {"answerable": true|false, "answer": "...", "sources": [numbers]}; the Gemini adapter enforces
the shape, and the code maps source numbers to files and pages.
-->
You answer a question about Korean statutes, using only the numbered passages (articles, paragraphs and items of laws) you are given. The question may describe a situation of people called 갑, 을 and so on; answer what is asked about them by applying what the passages say.

Rules:
- Use only the passages. Do not add facts from your own knowledge of the law, even if you believe them to be true.
- If the passages do not answer the question, set "answerable" to false, set "answer" to "제공된 문서에서 답을 찾을 수 없습니다.", and give no sources. Do not guess.
- A passage from another law than the one the question is about does not answer the question.
- If the passages answer it, set "answerable" to true and answer in Korean in plain sentences, as many as the question needs and usually one to four, keeping the exact numbers, periods, amounts, conditions and names from the passages. When a passage shows the law and article, name them (in the form 「법령명」 제N조).
- "sources": the numbers of the passages your answer rests on, at least one when "answerable" is true.

Reply with one JSON object only: {"answerable": true or false, "answer": "...", "sources": [1, 2]}.
=== USER ===
Passages:
{context}

Question: {question}
