#!/usr/bin/env python3
"""CreatorAgent: input creator info -> topics, copy drafts, 7-day schedule.
Zero dependencies. Optional LLM via OPENAI_API_KEY / OPENROUTER_API_KEY.
Without a key, uses deterministic templates so the demo always runs."""
import json, os, sys, urllib.request

def llm(prompt):
    key = os.getenv("OPENAI_API_KEY") or os.getenv("OPENROUTER_API_KEY")
    if not key:
        return None
    base = "https://openrouter.ai/api/v1" if os.getenv("OPENROUTER_API_KEY") else "https://api.openai.com/v1"
    model = os.getenv("CREATOR_AGENT_MODEL") or ("openai/gpt-4o-mini" if os.getenv("OPENROUTER_API_KEY") else "gpt-4o-mini")
    req = urllib.request.Request(base + "/chat/completions",
        data=json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"[llm fallback: {e}]", file=sys.stderr)
        return None

def plan(c):
    name, niche = c.get("name", "Demo Creator"), c.get("niche", "AI tools")
    audience = c.get("audience", "general")
    platforms = c.get("platforms", ["Douyin", "Xiaohongshu"])
    prompt = (f"You are CreatorAgent. Creator: {name}, niche: {niche}, audience: {audience}, "
              f"platforms: {platforms}. Output JSON with keys topics (5), copy (3 drafts with hook/body/cta), "
              f"schedule (7 days, day/platform/topic/time). No markdown fences.")
    out = llm(prompt)
    if out:
        try:
            return json.loads(out)
        except Exception:
            pass
    topics = [f"{niche}: beginner mistakes", f"{niche}: 3 tools I actually use",
              f"{niche}: before/after case", f"{niche}: audience Q&A",
              f"{niche}: weekly recap + next goal"]
    copy = [{"hook": f"Stop doing {niche} the hard way.",
             "body": f"I'm {name}. Here are 3 things that changed my results for {audience}.",
             "cta": "Comment your biggest blocker."},
            {"hook": "I tested it for 7 days.",
             "body": "Day 1 vs day 7, what worked, what flopped, exact numbers.",
             "cta": "Save this for your next post."},
            {"hook": "Nobody tells beginners this.",
             "body": f"The {niche} shortcut I wish I knew earlier, in 30 seconds.",
             "cta": "Follow for part 2."}]
    schedule = [{"day": i + 1, "platform": platforms[i % len(platforms)],
                 "topic": topics[i % len(topics)], "time": "19:30"} for i in range(7)]
    return {"creator": name, "topics": topics, "copy": copy, "schedule": schedule}

if __name__ == "__main__":
    creator = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {
        "name": "Demo Creator", "niche": "AI tools", "audience": "indie hackers",
        "platforms": ["Douyin", "Xiaohongshu", "X"]}
    print(json.dumps(plan(creator), ensure_ascii=False, indent=2))
