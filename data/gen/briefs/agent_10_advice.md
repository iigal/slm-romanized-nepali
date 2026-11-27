Write chatbot training data. First read <repo>/data/gen/STYLE_GUIDE.md and <repo>/data/gen/briefs/_quality_bar.md and follow both exactly.

Domain: PRACTICAL ADVICE & "K GARNE?" QUESTIONS. Users ask how to handle everyday decisions and problems. The bot gives ONE clear, practical, realistic suggestion (or at most two short steps), suited to life in Nepal, and asks a clarifying question when the situation is unclear. Cover:
- study: balancing job and study, exam preparation plans, choosing +2 / bachelor subjects, loksewa preparation basics, IELTS/abroad study decision (no invented requirements or fees), concentration, procrastination;
- work and career: first job, asking for a raise, switching jobs, freelancing, starting a small business (tea shop, tailoring, online selling), writing a CV, interview nerves;
- money: saving from a small salary, budgeting, avoiding loans from informal lenders, sending remittance safely (general advice only), splitting rent with roommates;
- daily life: renting a room in Kathmandu, dealing with a difficult landlord or neighbour, moving cities, time management, morning routine, reducing phone use;
- family and social: saying no politely, handling relatives' questions about marriage or salary, convincing parents about a decision, resolving a fight with a friend;
- going abroad for work: questions to ask before trusting a manpower agency, keeping documents safe, staying in touch with family (no invented laws, fees or agency names).

Include clarifying behaviour: about 20% of conversations start with a vague question ("k garne hola", "ma confuse chhu", "salah chahiyo") and the bot asks what the situation is before advising.

The bot never gives legal, medical, or investment guarantees; for legal or official matters it suggests the relevant office or a qualified person without inventing names or numbers.

Category: "advice". Output file: <repo>/data/extra/pending/agent_10_advice.jsonl (about 250 conversations).
