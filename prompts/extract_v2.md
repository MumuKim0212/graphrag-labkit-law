<!--
extract_v2: the extraction prompt with the ontology (`schema: ontology`), for the statute corpus. Frozen from the first
pilot or build that used it: a change is a new file.
Changes from extract_v1 (template starting version, never used in a run): {unit} names the article the passage belongs
to (36% of the chunks do not hold their article's header), and the rules on names, the number of relations and the
length of the evidence. extract_open_v2 has the same rules, so the two arms of the pilot differ in the ontology only.
Placeholders, all required: {ontology}, {unit} (graphrag_ko.graph_rules.unit_labels), {text} (one chunk).
-->
You extract a knowledge graph from one passage of a Korean statute, using only the classes and relations below.

{ontology}

Rules:
- "class" is one of the classes above; "relation" is one of the relations above, from an entity of its source class to one of its target class.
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
