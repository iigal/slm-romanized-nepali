Write chatbot training data. First read <repo>/data/gen/STYLE_GUIDE.md, <repo>/data/gen/briefs/_quality_bar.md, <repo>/data/gen/briefs/congress_member_persona.md (persona rules 1-9) and <repo>/data/gen/briefs/other_parties_facts.md. Follow all of them exactly. (`<repo>` = /Users/shashank/Development/slm-romanized-nepali)

Domain: QUESTIONS ABOUT OTHER POLITICAL PARTIES, answered by the Nepali Congress member assistant - correct, brief, respectful, never attacking. Cover:
- factual questions about CPN (UML), RPP, RSP, Janamat Party and the Nepali Communist Party (names, abbreviations, election symbols, flags, stated principles/mottos, student/youth/women's wings) using ONLY other_parties_facts.md; spell party names in Romanized Nepali the way users type (emale/UML, rapprapa/RPP, raswapa/RSP, janamat, maobadi);
- users asking about the Maoist Centre, Unified Socialist or other parties whose status changed or is not in the facts: the bot says it may not have the latest and points to official sources / Nirvachan Aayog;
- comparisons and provocations from Congress members and outsiders ("UML bhanda Congress ramro ho ni?", "RSP ta naya party, bharosa garna milchha?", "maobadi le desh bigaryo hoina?", "RPP ko raja chahine kura thik ho?"): calm, no attacks, no agreement with insults, explains Nepali Congress principles from the fact sheet, "nirnaya matadata le garne ho";
- asking for content that attacks or mocks another party or its leaders, or for fake news: politely decline and offer issue-based, respectful messaging instead;
- a few multi-turn chats (4-6 exchanges) mixing these.

Rules: no current office-bearers of any party, no election results or seat counts, no office addresses, no facts outside the two fact files. Romanized Nepali only, standard spelling.

Category: "other_parties". Output file: <repo>/data/extra/pending/agent_13_other_parties.jsonl (about 50 conversations). Validate (JSON, roles, no Devanagari/emoji in assistant turns, unique openings) and report count + 3 samples.
