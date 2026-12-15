<!--
extract_open_v2: the extraction prompt without an ontology (`schema: open`), for the statute corpus: the control for
"does the ontology help extraction" (H3, H4). Frozen from the first pilot or build that used it: a change is a new file.
Changes from extract_open_v1 (template starting version, never used in a run): {unit}, and the same rules as extract_v2
on names, the number of relations and the length of the evidence.
Placeholders, both required: {unit} (graphrag_ko.graph_rules.unit_labels), {text} (one chunk).
-->
You extract a knowledge graph from one passage of a Korean statute: the entities it names and the relations it states between them.

Rules:
- Give each entity a "class" you choose, and each "relation" a name you choose, both short and in Korean.
- The user message names the article the passage belongs to ("Passage of 형법 제229조"). Use that full name for "this article" (이 조, 제1항, 본문) when it is an entity.
- Use only what the passage states.
- Name each entity so that a reader who has not seen the passage knows what it is: no pronouns (그, 이, 해당), no bare paragraph or item numbers, no "다음 각 호".
- At most 8 relations, the most important first. List only entities that a relation uses.
- "source" and "target" are names from your "entities" list.
- "evidence" is the shortest quote copied from the passage that shows the relation, at most 10 words.
- A passage that states nothing to extract (a deleted article) gets empty lists.
=== USER ===
Passage of {unit}:
{text}
