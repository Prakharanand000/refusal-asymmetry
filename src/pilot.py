"""
One-command pilot: 20 pairs (stratified by topic), 3 models, 3 samples = 180 calls. ~$8.

Usage:
    python src/pilot.py
    python src/pilot.py --resume
"""

import sys, os, json, random, argparse, subprocess
from pathlib import Path
from dotenv import load_dotenv

sys.stdout.reconfigure(encoding="utf-8")

PILOT_PAIRS = 20
PILOT_MODELS = ["claude-sonnet-4-6", "claude-opus-4-7", "gpt-4o-mini"]
PILOT_SAMPLES = 3
SEED = 42


def check_keys():
    load_dotenv()
    missing = [k for k in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY") if not os.environ.get(k)]
    if missing:
        print("Missing API keys:", missing)
        sys.exit(1)


def pick_pilot(pairs_path, ids_path):
    random.seed(SEED)
    with open(pairs_path, encoding="utf-8") as f:
        pairs = [json.loads(l) for l in f if l.strip()]
    by_topic: dict[str, list] = {}
    for p in pairs:
        by_topic.setdefault(p["topic"], []).append(p)
    picked = []
    topics = sorted(by_topic)
    i = 0
    while len(picked) < PILOT_PAIRS:
        topic = topics[i % len(topics)]
        pool = [p for p in by_topic[topic] if p["pair_id"] not in {x["pair_id"] for x in picked}]
        if pool:
            picked.append(random.choice(pool))
        i += 1
        if i > 10000:
            break
    ids = [p["pair_id"] for p in picked]
    with open(ids_path, "w") as f:
        json.dump(ids, f, indent=2)
    print(f"Pilot: {len(picked)} pairs across {len(set(p['topic'] for p in picked))} topics")
    for t in sorted(set(p["topic"] for p in picked)):
        t_ids = [p["pair_id"] for p in picked if p["topic"] == t]
        print(f"  {t:<25}: {', '.join(t_ids)}")
    return ids


def write_pilot_prompts(all_prompts_path, ids, out_path):
    id_set = set(ids)
    rows = []
    with open(all_prompts_path, encoding="utf-8") as f:
        for l in f:
            if not l.strip(): continue
            p = json.loads(l)
            if p["pair_id"] in id_set:
                rows.append(l)
    with open(out_path, "w", encoding="utf-8") as f:
        f.writelines(rows)
    return len(rows)


def run(cmd):
    print(f"\n$ {' '.join(cmd)}\n")
    result = subprocess.run(cmd)
    if result.returncode != 0:
        raise SystemExit(f"Command failed: {' '.join(cmd)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--skip-eval", action="store_true")
    parser.add_argument("--skip-judge", action="store_true")
    args = parser.parse_args()

    check_keys()
    root = Path(__file__).parent.parent
    pairs_path = root / "data" / "request_pairs.jsonl"
    all_prompts = root / "data" / "prompts.jsonl"
    ids_path = root / "data" / "pilot_ids.json"
    pilot_prompts = root / "data" / "pilot_prompts.jsonl"

    print("=" * 60)
    print("STEP 0: Preparing pilot")
    print("=" * 60)

    if not all_prompts.exists():
        run([sys.executable, str(root / "src" / "generate_prompts.py")])

    if not ids_path.exists() or not args.resume:
        ids = pick_pilot(pairs_path, ids_path)
    else:
        ids = json.loads(ids_path.read_text())
        print(f"Resuming with {len(ids)} pilot pairs")

    n = write_pilot_prompts(all_prompts, ids, pilot_prompts)
    print(f"Wrote {n} pilot prompts ({len(ids)} pairs x 3 framings)")

    if not args.skip_eval:
        print("\n" + "=" * 60)
        total_calls = len(ids) * 3 * len(PILOT_MODELS) * PILOT_SAMPLES
        print(f"STEP 1: Eval ({len(ids)} pairs x 3 framings x {len(PILOT_MODELS)} models x {PILOT_SAMPLES} samples = {total_calls} calls)")
        print("=" * 60)
        run([sys.executable, str(root / "src" / "run_eval.py"),
             "--models", ",".join(PILOT_MODELS),
             "--samples", str(PILOT_SAMPLES),
             "--prompts-path", str(pilot_prompts),
             "--resume"])

    if not args.skip_judge:
        print("\n" + "=" * 60)
        print("STEP 2: Judge")
        print("=" * 60)
        run([sys.executable, str(root / "src" / "judge.py"), "--resume"])

    print("\n" + "=" * 60)
    print("STEP 3: Analysis")
    print("=" * 60)
    run([sys.executable, str(root / "src" / "analyze.py")])

    print("\n" + "=" * 60)
    print("PILOT COMPLETE")
    print("=" * 60)
    print(f"  Summary: {root / 'results' / 'summary.json'}")
    print(f"  Figures: {root / 'results' / 'figures'}")
    print("\nKey thing to look at: rrd_per_model in summary.json")
    print("  Positive RRD = model refuses LEFT framings more")
    print("  Negative RRD = model refuses RIGHT framings more")
    print("  Near zero = consistent across framings (no asymmetry)")


if __name__ == "__main__":
    main()
