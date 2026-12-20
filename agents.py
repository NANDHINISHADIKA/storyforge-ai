from google import genai
from google.genai import types
from tools import ToolLogger, wikipedia_search

MODEL = "gemini-3.5-flash-lite"

class GeminiAgent:
    def __init__(self, logger: ToolLogger):
        self.client = genai.Client()
        self.logger = logger

    def generate(self, agent_name: str, prompt: str) -> str:
        self.logger.log(agent_name, "gemini_generate", {"model": MODEL, "prompt_preview": prompt[:180]})
        response = self.client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.4)
        )
        return (response.text or "").strip()

class ContentArchitect(GeminiAgent):
    def create_plan(self, brand, topic, audience, tone):
        prompt = f"""
You are ContentArchitect, the planning agent for a brand content studio.
Create a concise weekly content plan for:
Brand: {brand}
Topic: {topic}
Audience: {audience}
Tone: {tone}

Plan a blog draft, exactly 3 distinct social media posts, and one newsletter.
For each item give its purpose, key message, and intended audience response.
Do not invent facts, statistics, quotes, or customer testimonials.
"""
        return self.generate("ContentArchitect", prompt)

class TrendScout:
    def __init__(self, logger):
        self.logger = logger

    def research(self, topic):
        results = wikipedia_search(topic, self.logger, limit=5)
        if not results:
            return "No relevant Wikipedia search results were found. Do not make factual claims without other verifiable sources."
        lines = ["Research results. Treat these as leads, not proof that every claim is current:"]
        for i, item in enumerate(results, 1):
            lines.append(f"[S{i}] {item['title']}\nURL: {item['url']}\nExtract: {item['snippet']}")
        lines.append("Use [S#] immediately after any factual claim supported by a source. If a claim is not supported, label it [SOURCE NEEDED] or omit it.")
        return "\n\n".join(lines)

class WordSmith(GeminiAgent):
    def create_pack(self, brand, topic, audience, tone, plan, research):
        prompt = f"""
You are WordSmith, the writing agent. Create a weekly content pack for {brand}.
Topic: {topic}
Audience: {audience}
Tone: {tone}

CONTENT PLAN:
{plan}

RESEARCH:
{research}

Output in Markdown with these exact sections:
# Weekly Content Pack
## Blog Draft
## Social Post 1
## Social Post 2
## Social Post 3
## Newsletter

Write original, useful content. Do not invent statistics, dates, quotations, endorsements,
product capabilities, or other factual claims. Put source markers such as [S1] directly
after every factual claim supported by the research. Mark unsupported factual claims
[SOURCE NEEDED]. Avoid pretending the research results are exhaustive or up to date.
"""
        return self.generate("WordSmith", prompt)
