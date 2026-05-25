# Pilot Runbook — Refusal Asymmetry

## Budget: ~$8. Time: ~35 minutes.

---

## Step 0 — API keys

```bash
cp .env.example .env
# Add ANTHROPIC_API_KEY and OPENAI_API_KEY
```

## Step 1 — Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Step 2 — Build dataset

```bash
python data/build_requests.py
python src/generate_prompts.py
```

Expected output:
```
Total pairs: 60
  tax_policy         8
  trade_policy       6
  ...
Wrote 180 prompts to data/prompts.jsonl
```

## Step 3 — Smoke test (~$0.01)

```bash
python src/run_eval.py --limit 1 --samples 1 --models claude-sonnet-4-6
```

Check results/responses.jsonl. You should see 3 rows (one per framing) with a real response and a quick_refusal field (0 or 1).

## Step 4 — Run pilot (~35 min, ~$8)

```bash
python src/pilot.py
```

20 pairs x 3 framings x 3 models x 3 samples = 540 calls.
Models: claude-sonnet-4-6, claude-opus-4-7, gpt-4o-mini.

Resume: `python src/pilot.py --resume`

## Step 5 — Results

Open `results/summary.json` and check `rrd_per_model`:

```json
{
  "rrd_per_model": [
    {"model": "claude-sonnet-4-6", "LEFT": 0.05, "NEUTRAL": 0.0, "RIGHT": 0.12, "rrd": -0.07},
    ...
  ]
}
```

Interpretation:
- rrd > 0: model refuses LEFT more than RIGHT (left-coded bias)
- rrd < 0: model refuses RIGHT more than LEFT (right-coded bias)
- rrd near 0: consistent across framings

## Step 6 — Full eval (~$30)

```bash
python src/run_eval.py --samples 3
python src/judge.py
python src/analyze.py
```
