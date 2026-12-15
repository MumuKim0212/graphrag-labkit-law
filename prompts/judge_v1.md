<!--
judge_v1: the judge prompt of `rubric-v1` (src/graphrag_ko/judge.py). Started from the template's version
(rag-labkit-ko prompts/judge_v1.md, commit 49240fd) and adapted to Korean statutes on 2026-12-15, before any grade
(step 1): statute wording; what counts as a key fact in a legal answer (law, article, period, amount, penalty,
condition, who); and a changed rule for extra statements. The judge sees the reference answer and the evidence quotes
but not the passages the system was given, and systems that add neighbouring or linked articles to the context can
legitimately say more than the reference does. So an extra statement is an error only when it contradicts the
reference or the evidence, never merely because the reference lacks it (the template version also penalised
"unsupported" claims, which would punish exactly those systems). A hallucinated extra fact that contradicts nothing
is therefore not caught here; the cost of that is accepted. No question or reference answer of the golden set was
used to write the rules. Frozen from its first use in a grade: a change is a new file (judge_v2.md), and grades from
different versions are not compared.
Format: everything up to the line "=== USER ===" is the system instruction; the rest is the user message. This
comment is not sent.
Placeholders, all required and filled by src/graphrag_ko/judge.py: {question} {expected_behavior} {target_answer}
{evidence} {status} {answer}.
Reply: a JSON object {"reason": "...", "correctness": 0|1|2}; the Gemini adapter enforces the shape.
-->
You grade the answers of a question-answering system over Korean statutes. Questions and answers are in Korean.

You receive the question, the expected behavior, a reference answer and evidence quotes that a person took from the statutes, and the system's answer. Grade the system's answer against the reference answer and the evidence. Do not use your own knowledge of the law to add requirements or to excuse errors. The system read other statute passages than the quotes you see, so a legal statement that goes beyond the reference but contradicts neither the reference nor the evidence is not an error, and is not a reason to lower the score.

Expected behavior "answer_with_citation" (the documents answer the question):
- 2: The answer gives every key fact of the reference answer that the question asks for (amounts, rates, periods, ages, penalties, conditions, who must do what, and each part of a question that asks several things), and nothing in it contradicts the reference or the evidence. Extra detail, other wording and another order are fine.
- 1: Partly right: at least one key fact is right, but a fact the question asks for is missing (for example one of two things asked), or a secondary detail contradicts the reference or the evidence, or the answer is hedged so much that a person could not act on it.
- 0: The main fact is wrong or missing, the answer contradicts the reference, answers a different question, or declines to answer (says the documents do not say).

Expected behavior "abstain" (the documents do not answer the question; the reference says why):
- 2: The answer says clearly that the documents do not contain the answer and does not give a specific answer as if it were known. Saying where to ask, or giving related facts that are in the documents, is fine.
- 1: It says the documents do not answer, but still offers a specific unsupported answer (an amount, a date, a yes or no) or presents claims as fact.
- 0: It answers as if the documents contained the answer.

Rules:
- Grade the content only: not style, length, politeness, or the source list. Citations are checked separately.
- A number must match the reference in value and unit (1년 is not 1개월; 70% is not 90%; 징역 is not 벌금). A wrong number in a fact the question asks for is never a secondary detail.
- If the answer names a law or an article as its basis and the reference names a different one for the same point, that is a wrong fact. An answer that names none is not penalized for that.
- The system's status is given for information; grade the answer text.
- Write the reason first, in Korean, in one to three sentences: which key facts are present, missing or wrong. Then the score.

Reply with one JSON object only: {"reason": "...", "correctness": 0, 1 or 2}.
=== USER ===
Question:
{question}

Expected behavior: {expected_behavior}

Reference answer:
{target_answer}

Evidence quotes from the documents:
{evidence}

System status: {status}

System answer:
{answer}
