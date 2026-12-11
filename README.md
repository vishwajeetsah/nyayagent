# NyayAgent ⚖️🤖

**Agentic Legal Aid Assistant with ML issue classification — access to justice, in plain language.**

[![CI](https://github.com/vishwajeetsah/nyayagent/actions/workflows/ci.yml/badge.svg)](https://github.com/vishwajeetsah/nyayagent/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-orange)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

A citizen describes their problem the way they would at a District Legal
Services Authority (DLSA) front desk — in English or Hinglish. NyayAgent's
**machine-learning layer** classifies the matter into a legal-aid category,
and its **agentic layer** plans and executes tool calls to check free-legal-aid
eligibility under **Section 12, Legal Services Authorities Act, 1987**, build a
document checklist, and produce a step-by-step action plan.

> Final eligibility and advocate assignment always rest with the competent
> Legal Services Authority. NyayAgent guides; it does not decide.

## Why

Free legal aid exists for crores of Indians under Section 12 — women, children,
SC/ST communities, persons with disability, disaster and atrocity victims,
industrial workmen, persons in custody, and low-income households. The first
barrier is not the law; it is knowing *which door to knock on, with which
papers*. NyayAgent removes that barrier.

## Architecture

```mermaid
flowchart TD
    A[Citizen problem<br/>English / Hinglish] --> B[Planner]
    B --> C[Tool: classify_issue<br/>TF-IDF word+char n-grams<br/>+ Logistic Regression]
    B --> D[Tool: eligibility_check<br/>Section 12 groups +<br/>State income limit]
    B --> E[Tool: document_checklist<br/>per-category papers]
    B --> F[Tool: next_steps<br/>DLSA process]
    C --> G[Executor + conversation memory]
    D --> G
    E --> G
    F --> G
    G --> H[Structured action plan]
    H -. optional .-> I[Google Gemini<br/>plain-language rewrite<br/>GEMINI_API_KEY]
```

- **ML layer** (`nyayagent/classifier.py`): TF-IDF over word n-grams (legal
  keywords) **and** character n-grams (robust to Hinglish spelling variation —
  *tankhwah/tankha*) feeding a class-balanced Logistic Regression. Returns
  category + confidence + top-3 alternatives.
- **Agentic layer** (`nyayagent/agent.py`): planner–executor with a tool
  registry (`nyayagent/tools.py`) and conversation memory. No external LLM key
  is required; an optional **Google Gemini** hook (`GEMINI_API_KEY`) rewrites
  the plan in simpler language and degrades gracefully when absent.
- **Knowledge layer**: Section 12 eligibility logic, per-category document
  checklists, and the DLSA process.

## Categories

Family & Matrimonial · Labour & Employment · Consumer Protection · Criminal
Defence & Victim Support · Land, Property & Tenancy · Women & Child
Protection · Senior Citizen Welfare · Disability Rights · Disaster Relief &
Caste Atrocity · General Civil & Documentation

## Quickstart

```bash
git clone https://github.com/vishwajeetsah/nyayagent.git
cd nyayagent
pip install -r requirements.txt
python scripts/train.py          # train + evaluate, saves models/classifier.joblib
python -m nyayagent "my employer has not paid my salary for 3 months"
```

Hinglish works too:

```bash
python -m nyayagent "baadh me fasal barbaad ho gayi, muawza nahi mila"
python -m nyayagent "online order me kharab product aaya, refund nahi mil raha" \
    --income 120000 --state "Madhya Pradesh"
```

Optional Gemini simplification:

```bash
export GEMINI_API_KEY="your-key"
python -m nyayagent "mere pati ne ghar se nikal diya" --simplify
```

## Sample output

```
NyayAgent — Legal Aid Action Plan
====================================
Your problem: my employer has not paid my salary for 3 months
Category: Labour & Employment (confidence 66%)
Also considered: land_property 5%, women_child 4%

Free legal aid eligibility: YES
  - Industrial workman — S.12(f)
  Note: Entitled to free legal services irrespective of income. Final
  determination rests with the competent Legal Services Authority.

Documents to carry:
  [ ] Aadhaar card
  [ ] Appointment letter / ID card / attendance record
  [ ] Payslips or bank statements showing salary
  [ ] PF/ESI number if any
  [ ] Termination letter (if issued)

Next steps:
  1. Visit the District Legal Services Authority (DLSA) front office ...
  ...
```

## ML evaluation (real run)

Seed dataset: **430 plain-language examples, 43 per category** (English +
Hinglish), authored for this project in `data/seed.jsonl`. Stratified 80/20
split, seed 42 (`python scripts/train.py`):

| Metric | Score |
|---|---|
| **Accuracy (held-out test, n=86)** | **0.674** |
| Macro precision | 0.700 |
| Macro recall | 0.674 |
| Macro F1 | 0.664 |

Per-class F1 ranges from 0.89 (labour) and 0.88 (criminal) to 0.40
(land/property) — overlapping vocabulary between family, women & child, and
land matters is the main error source, and the top target for more seed data.
This is a seed model: accuracy will climb as DLSA-grounded examples are added.
Contributions of real-world phrasings (no personal data) are welcome — see
[CONTRIBUTING.md](CONTRIBUTING.md).

## Tests

```bash
pip install pytest
pytest -q   # classifier, eligibility, agent plan + memory
```

CI runs training, tests, and a CLI smoke test on Python 3.10–3.12.

## Roadmap

- [ ] Grow seed data to 200+/category with DLSA front-desk phrasings; Hindi (Devanagari) support
- [ ] Replace placeholder State income limits with cited SLSA notifications for all States/UTs
- [ ] Gemini-backed planner for multi-turn intake (ask missing eligibility questions)
- [ ] WhatsApp-first interface for low-literacy users
- [ ] Integration with LegalAid India claim flow (filled application + checklist kit)
- [ ] Victim-compensation guidance module (Section 396, BNSS)

## Author

**Vishwajeet Sah** — B.A. LL.B. (Hons), Dr. Harisingh Gour Vishwavidyalaya,
Sagar (Central University) · Para Legal Volunteer, DLSA Sagar · Google Student
Ambassador · Builder of [LegalAid India](https://vishwajeetsah.github.io/legalaid-mp/)

[LinkedIn](https://www.linkedin.com/in/vishwajeetsah) ·
[GitHub](https://github.com/vishwajeetsah)

## License

MIT — see [LICENSE](LICENSE).
