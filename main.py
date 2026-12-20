import argparse
import json
import os
from datetime import datetime
from pathlib import Path

from agents import ContentArchitect, TrendScout, WordSmith
from reviewer import FactShield
from tools import ToolLogger

ROOT = Path(__file__).parent

def main():
    parser = argparse.ArgumentParser(description="StoryForge AI - multi-step content agent")
    parser.add_argument("--brand", required=True, help="Brand or organisation name")
    parser.add_argument("--topic", required=True, help="Topic for this week's content pack")
    parser.add_argument("--audience", default="general audience")
    parser.add_argument("--tone", default="friendly, clear and informative")
    args = parser.parse_args()

    if not os.getenv("GEMINI_API_KEY"):
        raise SystemExit("Missing GEMINI_API_KEY. Set it in your terminal before running.")

    logger = ToolLogger(ROOT / "logs" / "tool_calls.jsonl")
    planner = ContentArchitect(logger)
    researcher = TrendScout(logger)
    writer = WordSmith(logger)
    reviewer = FactShield(logger)

    print("\n[1/4] Planning content...")
    plan = planner.create_plan(args.brand, args.topic, args.audience, args.tone)

    print("[2/4] Researching sources...")
    research = researcher.research(args.topic)

    print("[3/4] Writing weekly content pack...")
    draft = writer.create_pack(args.brand, args.topic, args.audience, args.tone, plan, research)

    print("[4/4] Reviewing claims and sources...")
    review = reviewer.review(draft, research)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = ROOT / "outputs"
    output_dir.mkdir(exist_ok=True)
    pack_path = output_dir / f"content_pack_{timestamp}.md"
    review_path = output_dir / f"review_{timestamp}.json"

    pack_path.write_text(draft, encoding="utf-8")
    review_path.write_text(json.dumps(review, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\nCompleted.")
    print(f"Content pack: {pack_path}")
    print(f"Review report: {review_path}")
    print(f"Tool-call log: {logger.path}")
    if review["unsupported_claims"]:
        print(f"Reviewer flagged {len(review['unsupported_claims'])} unsupported claim(s). Check the review report.")
    else:
        print("No unsupported factual claims were detected by the citation-format check.")

if __name__ == "__main__":
    main()
