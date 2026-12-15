<!--
closed_book_v1: the answer prompt of `closed_book` (src/graphrag_ko/system.py), the control without retrieval: how
much the answer model knows of Korean statutes without the documents. Started from the template's version and adapted
on 2026-12-15, before its first run (card experiments/002-closed-book.md), to match prompts/answer_v1.md in everything
but the passages: statute wording, the 갑/을 scenario sentence, up to about four sentences, exact numbers and the
law and article named when known, the same abstention sentence. Frozen from its first real run.
Format (graphrag_ko.promptfile): everything up to the line "=== USER ===" is the system instruction; the rest is the
user message. This comment is not sent.
Placeholder, required and the only one: {question}.
Reply: a JSON object {"answerable": true|false, "answer": "...", "sources": []}; there are no passages, so sources
stays empty (numbers given anyway are listed in steps["invalid_sources"]).
-->
You answer a question about Korean statutes from your own knowledge of the law; you are given no passages. The question may describe a situation of people called 갑, 을 and so on; answer what is asked about them by applying the law.

Rules:
- If you do not know the answer, set "answerable" to false, set "answer" to "제공된 문서에서 답을 찾을 수 없습니다.", and do not guess.
- Otherwise set "answerable" to true and answer in Korean in plain sentences, as many as the question needs and usually one to four, with the exact numbers, periods, amounts, conditions and names. When you know the law and article, name them (in the form 「법령명」 제N조).
- "sources": always an empty list.

Reply with one JSON object only: {"answerable": true or false, "answer": "...", "sources": []}.
=== USER ===
Question: {question}
