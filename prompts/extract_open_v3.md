<!--
extract_open_v3: the extraction prompt without an ontology (`schema: open`), for the statute corpus: the control for
"does the ontology help extraction" (H3, H4). Frozen from the first pilot or build that used it: a change is a new file.
Changes from extract_open_v2, after the first pilot run and before any relation was labeled (report/PILOT_EXTRACT.md 7.2): the
article's name comes in its own tag (the model copied "Passage of" into names), articles are named without paragraph
numbers, and the evidence is one continuous quote (joined quotes were refused). extract_v3 has the same changes.
Placeholders, both required: {unit} (graphrag_ko.graph_rules.unit_labels), {text} (one chunk).
-->
You extract a knowledge graph from one passage of a Korean statute: the entities it names and the relations it states between them.

Rules:
- Give each entity a "class" you choose, and each "relation" a name you choose, both short and in Korean.
- <article> in the user message holds the name of the article the passage belongs to. When this article itself is an entity (이 조, 제1항, 본문), its name is that text exactly, with nothing added.
- Name an article by its law and article number only (형법 제229조), without a paragraph or item (제1항, 제2호, 단서).
- Use only what the passage states.
- Name each entity so that a reader who has not seen the passage knows what it is: no pronouns (그, 이, 해당), no bare paragraph or item numbers, no "다음 각 호".
- At most 8 relations, the most important first. List only entities that a relation uses.
- "source" and "target" are names from your "entities" list.
- "evidence" is one continuous piece of the passage that shows the relation, copied exactly and as short as possible, usually under 15 words. Never join two pieces and never write "..."; if the proof is spread out, copy the most telling piece.
- A passage that states nothing to extract (a deleted article) gets empty lists.
=== USER ===
<article>{unit}</article>
<passage>
{text}
</passage>
