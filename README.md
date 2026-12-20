# StoryForge AI

**A multi-agent content studio that turns a topic into a weekly brand content pack, with logged tool calls and a source-aware reviewer.**

## Mission

StoryForge AI follows a multi-step workflow:

1. **ContentArchitect** plans the weekly content.
2. **TrendScout** searches for background research and records source URLs.
3. **WordSmith** writes a blog draft, exactly three social posts, and a newsletter.
4. **FactShield** flags factual-looking statements that lack valid source markers.

The output is a Markdown content pack, a JSON review report, and a JSONL tool-call log.

## Project structure

```text
storyforge-ai/
├── main.py
├── agents.py
├── tools.py
├── reviewer.py
├── requirements.txt
├── README.md
├── .gitignore
├── outputs/
└── logs/
```

## Requirements

- Python 3.10+
- A Google Gemini API key
- Internet connection for Wikipedia search

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

Keep your API key private. Never commit it to GitHub.

## Run

```powershell
python main.py --brand "GreenLeaf" --topic "Reducing household food waste" --audience "young families" --tone "friendly and practical"
```

Replace the sample brand and topic with your chosen brand and weekly topic.

## Outputs

- `outputs/content_pack_<timestamp>.md` — blog, three social posts and newsletter.
- `outputs/review_<timestamp>.json` — FactShield findings.
- `logs/tool_calls.jsonl` — timestamped agent and tool-call records.

## Evaluation and limitations

FactShield checks whether factual-looking lines contain source markers that match the retrieved research list. It does **not** independently prove that a claim is true. Wikipedia search results are research leads and may be incomplete or outdated. A human reviewer should open each cited source and verify the claim before publication.

The Gemini model generates drafts and may make mistakes. This project is an educational prototype, not an autonomous publishing system. It does not publish content to social platforms.

## Suggested demo

Run the project with a topic that encourages factual statements. Show:
- the four-agent workflow in the terminal;
- the generated weekly content pack;
- the review report and any unsupported-claim catches;
- `logs/tool_calls.jsonl` as evidence that tool calls were logged.
