import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

class ToolLogger:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, agent, tool, inputs, outcome="started"):
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "agent": agent,
            "tool": tool,
            "inputs": inputs,
            "outcome": outcome,
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

def wikipedia_search(topic, logger, limit=5):
    """Search Wikipedia's public API and log the tool call."""
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query",
        "list": "search",
        "srsearch": topic,
        "format": "json",
        "utf8": 1,
        "srlimit": limit,
    })
    logger.log("TrendScout", "wikipedia_search", {"topic": topic, "limit": limit, "url": url})
    request = urllib.request.Request(url, headers={"User-Agent": "StoryForgeAI/1.0 (educational project)"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
        results = []
        for item in data.get("query", {}).get("search", []):
            title = item.get("title", "")
            results.append({
                "title": title,
                "url": "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
                "snippet": item.get("snippet", "").replace("<span class=\"searchmatch\">", "").replace("</span>", ""),
            })
        logger.log("TrendScout", "wikipedia_search", {"topic": topic}, outcome=f"success: {len(results)} results")
        return results
    except Exception as exc:
        logger.log("TrendScout", "wikipedia_search", {"topic": topic}, outcome=f"error: {type(exc).__name__}: {exc}")
        return []
