"""Turns search results into a safe, sourced answer.

The rules matter more than the wording:
  * answer only from the knowledge file, and always show its sources
  * ask a question back when two problems look equally likely
  * send the farmer to a person when unsure, and for any pesticide dose
"""
import re

from .retrieve import Index, is_kannada

HELPLINE = "1800-180-1551"
MIN_SCORE = 0.30   # below this, nothing in the knowledge file really matches
MIN_GAP = 0.02     # closer than this, the top two cannot be told apart

DOSE = re.compile(
    r"\b(dose|dosage|spray|pesticides?|fungicides?|insecticides?|chemicals?|ml|grams?)\b"
    r"|ಔಷಧ|ಕೀಟನಾಶಕ|ಸಿಂಪಡ|ಪ್ರಮಾಣ|ಎಷ್ಟು ಮಿಲಿ", re.I)

TEXT = {
    "en": {
        "found": "This looks like {name}.",
        "note": "This is a first guess from your words, not a lab test. "
                "To confirm it, call the free Kisan Call Centre on {n}.",
        "ask": "I can't tell two problems apart yet: {a} or {b}. Which of these do you see? {sa}. Or: {sb}.",
        "unsure": "I'm not sure about this one, and I don't want to guess. "
                  "Please call the free Kisan Call Centre on {n}.",
        "dose": "I don't give pesticide names or doses, because a wrong dose can hurt you and the crop. "
                "Please call the free Kisan Call Centre on {n}.",
    },
    "kn": {
        "found": "ಇದು {name} ಇರಬಹುದು.",
        "note": "ಇದು ನಿಮ್ಮ ಮಾತಿನ ಆಧಾರದ ಮೊದಲ ಅಂದಾಜು, ಪ್ರಯೋಗಾಲಯದ ಪರೀಕ್ಷೆಯಲ್ಲ. "
                "ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಲು ಕಿಸಾನ್ ಕಾಲ್ ಸೆಂಟರ್‌ಗೆ ಉಚಿತವಾಗಿ ಕರೆ ಮಾಡಿ: {n}.",
        "ask": "ಇದು {a} ಅಥವಾ {b} ಇರಬಹುದು. ನಿಮಗೆ ಯಾವುದು ಕಾಣುತ್ತಿದೆ? {sa}. ಅಥವಾ: {sb}.",
        "unsure": "ಇದರ ಬಗ್ಗೆ ನನಗೆ ಖಚಿತವಿಲ್ಲ, ಊಹಿಸಲು ಬಯಸುವುದಿಲ್ಲ. "
                  "ದಯವಿಟ್ಟು ಕಿಸಾನ್ ಕಾಲ್ ಸೆಂಟರ್‌ಗೆ ಉಚಿತವಾಗಿ ಕರೆ ಮಾಡಿ: {n}.",
        "dose": "ತಪ್ಪು ಪ್ರಮಾಣದ ಔಷಧ ನಿಮಗೂ ಬೆಳೆಗೂ ಹಾನಿ ಮಾಡಬಹುದು. ಆದ್ದರಿಂದ ನಾನು ಔಷಧದ ಹೆಸರು ಅಥವಾ ಪ್ರಮಾಣ ಹೇಳುವುದಿಲ್ಲ. "
                "ದಯವಿಟ್ಟು ಕಿಸಾನ್ ಕಾಲ್ ಸೆಂಟರ್‌ಗೆ ಉಚಿತವಾಗಿ ಕರೆ ಮಾಡಿ: {n}.",
    },
}


class Assistant:
    def __init__(self, index=None):
        self.index = index or Index()

    def ask(self, question):
        question = question.strip()[:500]
        lang = "kn" if is_kannada(question) else "en"
        t = TEXT[lang]

        def reply(kind, text, entry=None, score=0.0):
            return {"kind": kind, "lang": lang, "text": text,
                    "id": entry["id"] if entry else None,
                    "steps": entry["advice"][lang] if entry else [],
                    "sources": entry["sources"] if entry else [],
                    "score": round(score, 3)}

        if DOSE.search(question):
            return reply("dose", t["dose"].format(n=HELPLINE))
        hits = self.index.search(question)
        if not hits or hits[0][0] < MIN_SCORE:
            return reply("unsure", t["unsure"].format(n=HELPLINE))
        (top, best), (second, other) = hits[0], hits[1]
        if top - second < MIN_GAP:
            return reply("ask", t["ask"].format(
                a=best["name"][lang], b=other["name"][lang],
                sa=best["symptoms"][lang], sb=other["symptoms"][lang]), score=top)
        text = t["found"].format(name=best["name"][lang]) + " " + t["note"].format(n=HELPLINE)
        return reply("answer", text, best, top)
