# Margaret · Care Communication Studio

A local voice-enabled training prototype for practicing respectful conversations with a fictional 82-year-old resident who is reluctant to shower. The simulation tracks choices and preferences during a session, responds to pressure, and provides a short communication review.

## Run

Requires Python 3.10+ and a modern browser. Chrome is recommended for speech recognition.

```bash
python3 server.py
```

Open http://127.0.0.1:8000. Select **Start session**, allow microphone access, then select **Speak** for each turn. Replies are read aloud when **Speak replies aloud** is enabled. Typed input is also available. No API keys or package installation are required. If port 8000 is occupied, use `PORT=8001 python3 server.py`.

Browser speech recognition availability varies. Some browsers send audio to their own speech services. Check your browser settings and use only fictional practice content. Speech synthesis voices depend on the operating system. The app itself keeps session data in memory and does not record audio or write transcripts to disk.

## Demonstration

1. Start a session and say “Would you like me to close the door for privacy?”
2. Ask “How warm would you like the water?” Then ask “What did I say I would arrange?” to see preference recall.
3. Ask “Would you like to try a shower?” and observe Margaret’s tentative response.
4. End and review. Start another session and say “You have to shower right now” to demonstrate a refusal under pressure.
5. Say “I'm feeling overwhelmed” to trigger a trainer handoff. The **Pause for trainer** button also stops the session directly.

The system uses deterministic rules and session state. It does not use an LLM or clinical emotion detection. See [the design note](docs/design-note.md) for limitations and costs.

## Verify

```bash
python3 -m unittest discover -s tests -v
node --check web/app.js  # optional JavaScript syntax check
```

The API tests bind an ephemeral loopback port. Node is only needed for the optional syntax check.

## Structure

- `margaret/engine.py` — fictional dialogue, session state and feedback
- `server.py` — local HTTP API and static file server
- `web/` — accessible interface, original illustration and browser speech controls
- `tests/` — dialogue and HTTP integration tests
- `docs/design-note.md` — submission note

This is a local demonstration, not a production clinical training or assessment system.
