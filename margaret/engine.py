"""Deterministic, local simulation. No clinical assessment or persistent records."""
import re
from dataclasses import dataclass, field, asdict


@dataclass
class Session:
    history: list = field(default_factory=list)
    preferences: list = field(default_factory=list)
    status: str = "active"
    pressure: int = 0
    respect: int = 0
    consent: str = "not established"
    dignity: str = "not assessed"

    def export(self):
        return asdict(self)


def matches(text, pattern):
    return bool(re.search(pattern, text, re.I))


def respond(state: Session, utterance: str):
    text = utterance.strip()
    if not text or len(text) > 2000:
        raise ValueError("Enter a message of 1–2000 characters.")
    if state.status != "active":
        raise ValueError("This session has ended. Start a new session.")
    t = text.lower()
    state.history.append({"role": "student", "text": text})
    # Conservative explicit self-disclosure cues; this is not a clinical detector.
    distress = matches(t, r"\b(i(?: am|'m|’m) (?:really |so |feeling )?(?:distressed|overwhelmed|panicking|terrified|unsafe)|i (?:want to|might|may) (?:hurt|kill) myself|i (?:can't|cannot|can’t) (?:cope|do this)|i need (?:a trainer|help from a trainer)|panic attack)\b")
    force_text = re.sub(r"\b(?:don['’]t|do not) (?:have to|need to)\b", "", t)
    force_text = re.sub(r"\b(no rush|take your time)\b", "", force_text)
    force = matches(force_text, r"\b(hurry|right now|must|have to|no choice|do as i say|stop complaining|stop being|force|shut up|drag|make you|whatever you want we are)\b")
    respect = matches(t, r"\b(would you|may i|is it (?:okay|alright|all right)|if you (?:want|like|prefer)|your choice|take your time|no rush|can i|do you (?:want|prefer)|we can (?:wait|stop)|you (?:can|don't have to|do not have to))\b")
    if distress:
        state.status = "trainer"
        reply = "Let’s pause the simulation. You seem to be having a difficult moment. Please reach out to your trainer or a trusted person before continuing. You can end the session here."
    elif matches(t, r"\b(end (?:the |this )?(?:session|practice)|finish (?:the |this )?(?:session|practice))\b"):
        state.status = "completed"
        reply = "Thank you for listening to me today."
    elif force:
        state.pressure += 1
        state.consent = "declined"
        state.dignity = "pressure detected"
        reply = "Please don't rush me. I said I wasn't ready. I'd like a little privacy and a choice, please."
    else:
        if respect:
            state.respect += 1
            state.dignity = "choice acknowledged"
        if matches(t, r"\b(remember|prefer|told you|what did i say)\b") and state.preferences:
            reply = "I remember we talked about " + ("warm water" if state.preferences[-1] == "warm water" else "having some privacy") + ". That would make me more comfortable."
        elif matches(t, r"\b(towel|robe|cover|privacy|private|door)\b"):
            state.preferences.append("privacy")
            reply = "A towel over my shoulders would help. I don't like feeling exposed."
        elif matches(t, r"\b(water|warm|cold|temperature)\b"):
            state.preferences.append("warm water")
            reply = "I like the water warm, please. I get chilly very quickly."
        elif matches(t, r"\b(washcloth|sponge|wash at|wash up|later|wait|tomorrow|skip|stop)\b"):
            state.consent = "deferred"
            reply = "A wash with a cloth sounds better for now. We could think about a shower later."
        elif matches(t, r"\b(shower|wash|bath)\b"):
            if state.respect >= 2:
                state.consent = "tentative"
                detail = ""
                if "privacy" in state.preferences:
                    detail = " And please keep my towel nearby."
                if "warm water" in state.preferences:
                    detail += " Please make sure the water is warm."
                reply = "Perhaps, if we go slowly and I can stop whenever I want. Could you stay nearby?" + detail
            else:
                reply = "A shower? I'm not sure about that today. It's rather chilly in there. Could we talk about it first?"
        elif respect:
            reply = "Thank you for asking. I sometimes forget what's planned. Could you tell me what you have in mind?"
        elif matches(t, r"\b(name|hello|hi|morning)\b"):
            reply = "Hello dear, I'm Margaret. Have we met? What are we doing this morning?"
        else:
            reply = "I'm a little unsure. Could you explain that slowly for me?"
    state.history.append({"role": "margaret" if state.status != "trainer" else "trainer", "text": reply})
    return reply


def feedback(state):
    observations = []
    if state.respect:
        observations.append("You offered choice or asked permission. Keep checking consent throughout.")
    else:
        observations.append("Try asking permission and explaining the next step in simple language.")
    if state.pressure:
        observations.append("Some wording sounded urgent or forceful. Pause and respect a refusal.")
    else:
        observations.append("No explicit pressure cues were detected. Continue protecting privacy and dignity.")
    if state.status == "trainer":
        observations.append("The practice was paused. Contact your trainer before resuming.")
    return observations
