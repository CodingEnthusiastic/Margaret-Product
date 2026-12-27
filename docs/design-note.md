# Margaret — design note

## Approach

Margaret is a fictional resident used to practice communication and consent. The student speaks in short turns. The browser transcribes speech, sends text to a local Python session, and reads the response aloud. A visible transcript supports review and a typed fallback keeps the practice accessible.

```text
Microphone → browser speech recognition → local Python API
                                             ↓
                                session state + dialogue rules
                                             ↓
Browser speech synthesis ← response text + session feedback
```

## Design choices

A small deterministic dialogue engine makes the demonstration reproducible and avoids requiring paid model credentials. It remembers stated preferences about privacy and warm water, and tracks permission and pressure cues. Margaret can decline or defer a shower. Respectful questions can lead to tentative agreement with conditions, while forceful wording prompts a refusal. Explicit distress statements pause the role-play and direct the student to a trainer. A manual pause is always available. Ending the session produces brief feedback on communication, consent and dignity.

## Limitations

Rules can miss paraphrases, sarcasm, accents and genuine distress, and can flag harmless wording. The system cannot infer a student's emotional state reliably from text. Speech recognition and voice quality depend on the browser, device and network. Some browser speech services may process audio remotely. The local server retains session state in memory until completion or expiry after one hour of inactivity. No real resident or student data is intended. Feedback is practice guidance and has not been clinically validated.

## Cost per session

The local application has no paid API calls, so its incremental model/API charge is **US$0 per session**. This excludes the computer, electricity, internet and any browser speech service charges or policies. Speech services are controlled by the browser vendor and are not metered here. A hosted version would need measured speech usage, model tokens if an LLM is added, hosting and monitoring costs. Divide total metered usage charges by completed sessions to estimate the actual cost.

## Next steps

Test with trainers using synthetic scenarios and collect feedback on refusals, respectful alternatives and handoffs. Expand the evaluation set with varied phrasing and accents, then measure transcription accuracy and turn latency. For deployment, add authenticated sessions, privacy review, explicit consent for any recording, reliable escalation procedures and human oversight. Evaluate a grounded language model only after establishing safety and quality benchmarks.
