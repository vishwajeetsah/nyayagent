# Contributing to NyayAgent

Thanks for helping make legal aid reachable for every citizen.

## Ways to contribute
- **Seed data**: add plain-language problem statements (English, Hinglish, or
  other Indian languages) to `data/seed.jsonl` — one JSON object per line:
  `{"text": "...", "label": "<category>"}`. No real personal data, please.
- **Categories & checklists**: improve document checklists in
  `nyayagent/knowledge.py` with DLSA-grounded practice.
- **Eligibility data**: replace placeholder State income limits in
  `nyayagent/eligibility.py` with cited SLSA notifications.
- **Code**: planner tools, language support, evaluation.

## Development
```bash
pip install -r requirements.txt pytest
python scripts/train.py
pytest -q
```

## Rules
- Every change keeps tests green and adds tests for new behaviour.
- Legal content must cite its source (Act/section/notification).
- Final eligibility always rests with the Legal Services Authority — the
  software guides, it does not decide.
