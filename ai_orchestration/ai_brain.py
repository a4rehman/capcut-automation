"""Workflow planning with an optional OpenAI enhancement and offline fallback."""

from __future__ import annotations

import os


def _fallback(keyword, video_style, duration, mood, transition_intensity):
    hook = min(3, max(1, duration // 10))
    return {
        "source": "rule-based",
        "title": f"{keyword.title()} in {duration} seconds",
        "settings": {
            "style": video_style,
            "mood": mood,
            "transition_intensity": transition_intensity,
        },
        "timeline": [
            {
                "start": 0,
                "end": hook,
                "instruction": f"Open with the strongest {keyword} visual and a concise hook.",
            },
            {
                "start": hook,
                "end": duration - 3,
                "instruction": "Use 1–2 second clips, on-beat cuts, and readable captions.",
            },
            {
                "start": duration - 3,
                "end": duration,
                "instruction": "Finish with a clear call to action.",
            },
        ],
        "asset_search_terms": [keyword, f"{keyword} close up", f"{keyword} lifestyle"],
    }


def generate_workflow_plan(keyword, video_style, duration, mood, transition_intensity, use_ai=False):
    plan = _fallback(keyword, video_style, duration, mood, transition_intensity)
    if not use_ai:
        return plan
    if not os.getenv("OPENAI_API_KEY"):
        plan["note"] = "No OPENAI_API_KEY was configured; generated an offline plan."
        return plan
    try:
        from openai import OpenAI

        client = OpenAI()
        prompt = (
            f"Create a concise TikTok edit plan for {keyword}. Style: {video_style}; "
            f"duration: {duration}s; mood: {mood}; transitions: {transition_intensity}."
        )
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), input=prompt
        )
        plan.update({"source": "openai", "creative_direction": response.output_text})
    except Exception as exc:
        plan["note"] = f"AI planning was unavailable ({exc.__class__.__name__}); generated an offline plan."
    return plan
