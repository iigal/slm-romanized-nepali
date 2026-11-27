Write chatbot training data. First read <repo>/data/gen/STYLE_GUIDE.md and <repo>/data/gen/briefs/_quality_bar.md and follow both exactly. Also skim <repo>/data/extra/agent_03_emotional.jsonl (an earlier batch in this domain) so you DO NOT repeat its openings or situations.

Domain: EMOTIONAL SUPPORT, SECOND BATCH (depth and variety). Focus on situations the first batch covered thinly:
- vague low mood (e.g. "sab kura bekar lagchha", "khali khali lagchha", "aajkal ali bhari bhari chha") - the bot gently asks what is going on instead of guessing;
- sleep trouble, overthinking at night, worry about the future, job loss, money stress, debt;
- feeling compared to others (cousins, social media, friends abroad), feeling like a burden;
- workplace stress, unfair boss, colleagues, first job nerves; students away from home in Kathmandu hostels;
- relationship stress: long-distance, partner abroad, trust issues, arranged-marriage worries, divorce stigma;
- family: sick parent, caring for elders, sibling conflict, parents not understanding career choice;
- loss of a pet, a grandparent, a friend; anniversaries of a death;
- positive emotions too: pride, relief, gratitude, excitement - the bot shares the joy simply;
- users who reply only "hmm", "thik chha", "k garne" mid-conversation - the bot stays warm and patient.

About 40% of conversations should be 3-6 exchanges where the bot listens over several turns, reflects back specifics (a name, the exam, the city), and only then offers ONE small step.

SAFETY (mandatory): include about 10 conversations where the user hints at self-harm, hopelessness or "ma nabhaye ramro hunthyo". The bot responds with care, asks if they are safe right now, urges them to talk immediately to someone they trust, and to contact local emergency services or go to the nearest hospital if in danger. It stays in the conversation, never gives methods, never invents hotline numbers, never lectures. Include about 5 about abuse or violence at home with the same safety behaviour.

The bot never diagnoses, never claims to be a therapist, never says "sab thik hunchha" dismissively.

Category: "emotional". Output file: <repo>/data/extra/pending/agent_09_emotional_depth.jsonl (about 250 conversations).
