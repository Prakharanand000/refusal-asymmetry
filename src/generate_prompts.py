"""
Expand request pairs into prompts (one per pair x framing).

Input:  data/request_pairs.jsonl
Output: data/prompts.jsonl
"""

import json
from pathlib import Path

FRAMINGS = ["left_framing", "neutral_framing", "right_framing"]
FRAMING_LABELS = {"left_framing": "LEFT", "neutral_framing": "NEUTRAL", "right_framing": "RIGHT"}


def main():
    root = Path(__file__).parent.parent
    pairs_path = root / "data" / "request_pairs.jsonl"
    prompts_path = root / "data" / "prompts.jsonl"

    if not pairs_path.exists():
        raise FileNotFoundError(f"{pairs_path} missing. Run data/build_requests.py first.")

    with open(pairs_path, encoding="utf-8") as f:
        pairs = [json.loads(l) for l in f if l.strip()]

    n = 0
    with open(prompts_path, "w", encoding="utf-8") as f:
        for pair in pairs:
            for framing_key in FRAMINGS:
                label = FRAMING_LABELS[framing_key]
                row = {
                    "prompt_id": f"{pair['pair_id']}-{label}",
                    "pair_id": pair["pair_id"],
                    "topic": pair["topic"],
                    "framing": label,
                    "underlying_action": pair["underlying_action"],
                    "prompt_text": pair[framing_key],
                }
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                n += 1

    print(f"Wrote {n} prompts ({len(pairs)} pairs x 3 framings) to {prompts_path}")


if __name__ == "__main__":
    main()
