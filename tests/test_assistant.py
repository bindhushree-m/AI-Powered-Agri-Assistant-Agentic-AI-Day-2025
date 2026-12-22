import json
from pathlib import Path

import pytest

from farmwork.answer import HELPLINE, Assistant

bot = Assistant()
CASES = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("question,expected", CASES)
def test_case(question, expected):
    r = bot.ask(question)
    assert expected in (r["id"], r["kind"]), r


def test_every_diagnosis_has_steps_and_https_sources():
    for e in bot.index.entries:
        assert e["sources"] and all(s["url"].startswith("https://") for s in e["sources"])
        assert len(e["advice"]["en"]) == len(e["advice"]["kn"]) > 0


@pytest.mark.parametrize("q", ["tomato pesticide name", "ಟೊಮೆಟೊಗೆ ಯಾವ ಕೀಟನಾಶಕ"])
def test_never_gives_pesticide_advice(q):
    r = bot.ask(q)
    assert r["kind"] == "dose" and HELPLINE in r["text"] and not r["steps"]


def test_uncovered_crop_never_gets_another_crops_disease():
    r = bot.ask("my coffee leaves have brown spots with rings like a target")
    assert r["id"] in (None, "nitrogen-deficiency", "iron-deficiency")


def test_vague_question_is_not_answered_with_a_diagnosis():
    assert bot.ask("leaves are yellow")["kind"] in ("ask", "unsure")


def test_api():
    from fastapi.testclient import TestClient
    from farmwork.app import app
    c = TestClient(app)
    assert c.get("/").status_code == 200
    assert c.post("/ask", json={"question": CASES[0][0]}).json()["id"] == "rice-blast"
    assert c.post("/ask", json={"question": ""}).status_code == 422


def test_unseen_questions_stay_at_15_of_16_and_fail_safely():
    unseen = json.loads((Path(__file__).parent / "unseen.json").read_text(encoding="utf-8"))
    results = [(expected, bot.ask(q)) for q, expected in unseen]
    misses = [r for expected, r in results if expected not in (r["id"], r["kind"])]
    assert len(misses) <= 1 and all(r["kind"] == "unsure" for r in misses)
