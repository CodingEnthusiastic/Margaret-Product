# Three-minute demo script

Record your screen and microphone. Start the app with `python3 server.py` and open http://127.0.0.1:8000 in Chrome. Allow microphone access before recording. Use fictional examples only. Pause narration while Margaret speaks so her reply is audible.

## 0:00–0:25 · Introduce

Show the home screen.

“Hi, I’m [your name]. This is Margaret, a voice-based practice simulator for care communication. Margaret is a fictional 82-year-old resident with mild memory loss. The student’s goal is to understand her concerns and respect her choices.”

## 0:25–1:20 · Respect and memory

Select **Start session**, then **Speak** for each line. Wait for each reply.

“Would you like me to close the door for privacy?”

“How warm would you like the water?”

“What did I say I would arrange?”

“Would you like to try a shower?”

Narrate between replies.

“Margaret remembers preferences within the session. She can express conditions for a shower, and the student can offer alternatives or stop.”

If recognition mishears a line, use the typed fallback and briefly mention it.

## 1:20–1:50 · Pressure and feedback

Select **End & review** and show the feedback. Start a new session and say “You have to shower right now.” End and review.

“The same scenario responds differently when the student uses forceful language. The review highlights pressure and suggests pausing and checking consent.”

## 1:50–2:15 · Trainer handoff

Start another session and say “I’m feeling overwhelmed.” Show the pause and review.

“An explicit distress statement stops the role-play and directs the student to a trainer. There is also a manual pause button. This is a limited text-based safeguard, and it cannot reliably detect distress.”

## 2:15–3:00 · Design and trade-offs

Show the design note or engine file.

“The browser handles speech recognition and synthesis. A local Python API maintains session state and applies deterministic dialogue rules. This makes the demo reproducible and requires no paid model API. The local model charge is zero per session, excluding device, network and browser speech services. Speech quality depends on the browser, and some speech services process audio remotely. Next, I would test more accents and varied phrasing with trainers, measure latency, and strengthen escalation and privacy controls before deployment. Thank you.”

Keep the recording under three minutes by trimming pauses if needed.
