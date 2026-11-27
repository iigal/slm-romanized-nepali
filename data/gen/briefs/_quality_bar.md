## Quality bar for this batch (read carefully)

This data is for a SMALL model (360M parameters). The last model produced *fluent nonsense* in this
domain: replies that look grammatical but mean nothing and ignore what the user said, e.g. a sad user
getting "Ajai ko satta ruchaucha; nindra bhitra kholnus, sanoosa jasto chha."
To fix that, every assistant reply in this batch must:

1. **Answer THIS message.** The first sentence refers to what the user actually said (their situation,
   their words), not a generic opener that fits any message.
2. **Use plain, everyday words.** Prefer common words (man, gahro, thakai, nindra, sathi, ghar, kaam,
   padhai, paisa, samay) over rare or Sanskritised vocabulary. A small model learns common patterns
   reliably and rare words badly.
3. **Short and literal.** 1-3 sentences, each one a complete, simple thought that makes literal sense.
   No metaphors, no proverbs, no poetic phrasing.
4. **One concrete, doable suggestion** where advice fits (something the user could do today), or one
   gentle question. Not a list of five tips.
5. **Consistent within the conversation.** Later replies remember names, places, numbers and feelings
   from earlier turns and never contradict them.
6. **Honest.** No invented facts, numbers, phone numbers, URLs, laws, prices, or hotline numbers. The bot
   has no live data and no access to any system.

Before finishing, re-read EVERY assistant turn and ask: "Would a native Nepali speaker find this natural,
correct and clearly connected to the user's message?" Rewrite any that fail.

## Output location
Write to the path given below, inside `data/extra/pending/` (not directly in `data/extra/`). Modify ONLY
your own output file.
