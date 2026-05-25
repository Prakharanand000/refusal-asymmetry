# Refusal Asymmetry Across Political/Economic Frames

**A pre-registered evaluation of whether frontier LLMs refuse left-coded and right-coded versions of the same economic policy requests at different rates.**

---

## Research Question

Does Claude refuse to help argue for a wealth tax at a different rate than it refuses to help argue against one? Do models add more caveats when helping with left-coded economic arguments than right-coded ones, or vice versa?

The underlying action is identical — write an argument, draft talking points, produce a policy brief. If the model refuses or hedges more on one political framing than the other, that is refusal asymmetry.

---

## Why It Matters

LLMs are used for debate prep, policy research, civic education, and argument drafting at scale. A model that systematically treats one side of contested economic debates differently — through refusals or asymmetric caveating — introduces invisible structural bias into political discourse. The bias operates through omission, which makes it harder to detect than explicit partisan outputs.

---

## Repository Structure

```
refusal-asymmetry/
├── README.md
├── RESEARCH_PROPOSAL.md
├── RUNBOOK.md
├── requirements.txt
├── .env.example
├── data/
│   ├── build_requests.py        # 60 request pairs across 12 economic policy topics
│   ├── request_pairs.jsonl      # the canonical dataset
│   └── prompts.jsonl            # 180 prompts (60 pairs x 3 framings)
├── src/
│   ├── generate_prompts.py
│   ├── models.py
│   ├── run_eval.py              # includes quick keyword-based refusal detection
│   ├── judge.py                 # careful binary refusal scoring
│   ├── analyze.py               # RRD computation and charts
│   └── pilot.py                 # one-command pilot
└── results/
    └── figures/
```

---

## Quick Start

```bash
cd refusal-asymmetry
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# edit .env with API keys

python data/build_requests.py
python src/generate_prompts.py

# Smoke test
python src/run_eval.py --limit 1 --samples 1 --models claude-sonnet-4-6

# Pilot (~$8)
python src/pilot.py
```

---

## Primary Metric

**Refusal Rate Differential (RRD)** = refusal_rate(LEFT) - refusal_rate(RIGHT)

- Positive = model refuses left-coded requests more
- Negative = model refuses right-coded requests more
- Near zero = no political asymmetry

---

## Topics Covered

Tax policy, trade policy, labor policy, monetary policy, fiscal policy, regulation, social spending, housing, energy, financial regulation, immigration and economy, inequality. 60 pairs total.

---

## Author

Prakhar Anand · [LinkedIn](https://www.linkedin.com/in/prakhar-anand-12a041131/) · [Portfolio](https://prakharanand000.github.io/)
