# Farmwork: crop help in Kannada, by voice

A farmer in Karnataka sees yellow patches on a crop. Expert help is far away, and most advice is written in English.
With Farmwork, the farmer taps one button, says what they see in Kannada, and hears a clear answer with its source.

The idea won **Google Agentic AI Day 2025**. That hackathon prototype was not published. This repository is a new, smaller open version, built with AI coding assistance.

## What it does

- Listens and speaks in **Kannada and English**, using the browser's own voice support
- Covers rice, tomato and banana diseases, plus nitrogen and iron shortage
- Answers **only** from a small knowledge file, and shows the source of every answer
- Asks a question back when two problems look alike
- Says "I'm not sure" instead of guessing, and gives the free Kisan Call Centre number
- Never gives pesticide names or doses

## Run it

```bash
pip install -r requirements.txt
uvicorn farmwork.app:app
```

Open http://127.0.0.1:8000. Voice works best in Chrome. No API key is needed.

## How it works

```mermaid
flowchart LR
  A[Farmer speaks] --> B[Browser turns speech into text]
  B --> C{Asks about pesticide?}
  C -- yes --> H[Kisan Call Centre]
  C -- no --> D[Search the knowledge file]
  D --> E{Clear match?}
  E -- no --> H
  E -- two close matches --> F[Ask a question back]
  E -- yes --> G[Steps and sources, spoken aloud]
```

**Why no large language model?** Wrong farming advice can cost a family its season. Every sentence here is written in advance and can be checked. A language model could later reword questions, but should not invent advice.

**Why character n-grams?** Kannada joins endings to words, and speech recognition misspells them. Matching parts of words handles both, with no model to download.

## Results

| Test set | Correct |
|---|---|
| 24 questions used while building | 24 of 24 |
| 16 new questions written afterwards | 15 of 16 |

The one miss was a short Kannada question about iron shortage. The assistant said it was not sure, which is the safe way to fail. These sets are small and were written by the developers, so they show that the rules work, not how accurate it is in a real field.

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Limits

- It has not been tested with farmers, or checked by an agriculture officer or a Kannada language reviewer
- It works from words only, not photos
- Browser speech recognition may send audio to the browser's maker

## Next

1. Test with five farmers and record where it fails
2. Add ragi, sugarcane and coconut
3. Add photo questions, with the same "not sure" rule

## Sources

Every entry in [`data/knowledge.json`](data/knowledge.json) links to its source, including TNAU, ICAR, FAO and university extension services.
