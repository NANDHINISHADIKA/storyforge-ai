import re
from tools import ToolLogger

class FactShield:
    """Checks source-marker discipline and flags claims needing human verification."""
    SOURCE_PATTERN = re.compile(r"\[S(\d+)\]")

    def __init__(self, logger: ToolLogger):
        self.logger = logger

    def review(self, draft: str, research: str):
        self.logger.log("FactShield", "source_marker_review", {"draft_characters": len(draft)})
        valid_sources = set(re.findall(r"\[S(\d+)\]", research))
        unsupported = []
        for line_number, line in enumerate(draft.splitlines(), start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or stripped.startswith(("-", "*")):
                continue
            if "[SOURCE NEEDED]" in stripped:
                unsupported.append({
                    "line": line_number,
                    "claim": stripped,
                    "reason": "Writer explicitly marked this claim as needing a source."
                })
                continue
            markers = self.SOURCE_PATTERN.findall(stripped)
            if markers and not any(marker in valid_sources for marker in markers):
                unsupported.append({
                    "line": line_number,
                    "claim": stripped,
                    "reason": "Source marker does not match a source in the research results."
                })
            elif not markers and looks_factual(stripped):
                unsupported.append({
                    "line": line_number,
                    "claim": stripped,
                    "reason": "Potential factual claim has no source marker; verify it or add a source."
                })

        result = {
            "status": "NEEDS_HUMAN_REVIEW" if unsupported else "NO_FORMAT_FLAGS",
            "reviewer": "FactShield",
            "unsupported_claims": unsupported,
            "note": "This is a rule-based citation check, not independent fact verification. A human must open sources and verify accuracy, relevance and freshness."
        }
        self.logger.log("FactShield", "source_marker_review", {"flagged_claims": len(unsupported)}, outcome=result["status"])
        return result

def looks_factual(text):
    # Heuristic: prose sentences are reviewed; headings and short calls to action are skipped.
    if len(text.split()) < 7:
        return False
    lowered = text.lower()
    opinion_or_cta = ("we believe", "discover", "try", "join us", "learn more", "imagine")
    return not any(phrase in lowered for phrase in opinion_or_cta)
