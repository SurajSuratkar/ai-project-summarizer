# backend/services/ideas.py
from typing import List, Dict, Any
from models.llm import DeepSeekClient
import re
import json
import textwrap
import random

# System prompts
SYSTEM_SUMMARY = """You are an expert research assistant.
Write extremely precise, short, faithful summaries (no fluff, no hallucinations).
Use layperson-friendly language while preserving key technical points.
Target length: ~160 words. Do not exceed 220 words. Only include what's in the paper text."""

SYSTEM_IDEAS = """You are a senior research mentor with experience guiding student projects.
Produce a JSON object with three keys: "easy", "intermediate", "advanced".
Each key maps to an array of exactly 10 project ideas (strings or small JSON objects).
Each idea must be: concise (2-6 sentences), grounded in the provided paper keypoints, and include:
- motivation (1 sentence),
- core approach (1 sentence),
- suggested dataset(s) (short),
- evaluation metrics (short),
- a 6-8 week scope (short bullets or comma-separated).
Return valid JSON only, e.g.:

{
  "easy": [
    "Idea title — Motivation: ... Approach: ... Datasets: ... Metrics: ... Scope: Week1-Week6: ..."
  ],
  "intermediate": [ ... ],
  "advanced": [ ... ]
}

Constraints:
- Do not hallucinate facts about datasets (use generic public dataset names if unsure, e.g., 'CIFAR-10, MNIST, or dataset X from the paper').
- Each idea should reference which uploaded file(s) inspired it by filename in parentheses, e.g. (from: paper1.pdf).
- Keep each idea self-contained and actionable for a 6–8 week student project.
- If the uploaded papers offer multiple directions, synthesize cross-paper ideas when appropriate.
- Do not include anything other than the JSON object in your response.
"""

# --- Helper extractive fallback for summary (unchanged) ---
def extractive_summary(text: str, max_sentences: int = 6) -> str:
    sents = re.split(r'(?<=[.!?])\s+', (text or "").strip())
    sents = [s.strip() for s in sents if len(s.strip()) > 30]
    if not sents:
        return (text or "")[:800]
    return " ".join(sents[:max_sentences]).strip()

# --- Heuristic idea generator (fallback) ---
def heuristic_ideas_json(topic: str, ranked_files: List[str], keypoints: List[str], k_each: int = 10) -> Dict[str, List[str]]:
    """
    Create easy/intermediate/advanced ideas purely heuristically based on keypoints.
    Returns a dict with keys 'easy', 'intermediate', 'advanced'.
    """
    def make_idea(filename: str, kp: str, difficulty: str, idx: int) -> str:
        title = f"{difficulty.title()} Project {idx+1}: Reproduce & extend {filename}"
        # craft variations by difficulty
        if difficulty == "easy":
            approach = "Reproduce the main result and run a small ablation (change one hyperparameter or augment data)."
            scope = "Week1-2: reproduce baseline; Week3: implement small change; Week4: run experiments; Week5: analyze; Week6: write report."
            datasets = "Use dataset from the paper or a small public dataset."
            metrics = "Same as paper + basic accuracy/precision/recall."
        elif difficulty == "intermediate":
            approach = "Reproduce baseline, implement one method variant (e.g., add regularization or alternative encoder), and run comparative experiments."
            scope = "Week1-2: reproduce; Week3-4: implement variant & tune; Week5: run experiments; Week6: analyze & report."
            datasets = "Paper dataset plus one additional benchmark dataset."
            metrics = "Paper metrics + ablation tables, statistical tests."
        else:  # advanced
            approach = "Re-implement pipeline and design a novel extension (new architecture or multi-dataset evaluation) and perform extensive experiments."
            scope = "Week1-2: reproduce baseline; Week3-4: implement extension; Week5-6: large experiments & analysis; Week7-8: write paper-style report."
            datasets = "Multiple datasets (paper dataset + large public benchmark)."
            metrics = "Paper metrics + robustness, runtime, and scalability metrics."
        # include snippet from keypoints for grounding (first line)
        kp_line = kp.splitlines()[0] if kp else ""
        idea = (
            f"{title} — Motivation: Build on {kp_line or filename} to validate and slightly extend results. "
            f"Approach: {approach} Datasets: {datasets}. Metrics: {metrics}. Scope: {scope} (from: {filename})"
        )
        return idea

    easy, mid, adv = [], [], []
    # Ensure we have a keypoint per file by cycling if needed
    n_files = len(ranked_files) or 1
    for i in range(k_each):
        f = ranked_files[i % n_files] if ranked_files else f"paper{i+1}.pdf"
        kp = keypoints[i % len(keypoints)] if keypoints else ""
        easy.append(make_idea(f, kp, "easy", i))
        mid.append(make_idea(f, kp, "intermediate", i))
        adv.append(make_idea(f, kp, "advanced", i))
    return {"easy": easy, "intermediate": mid, "advanced": adv}

# --- Main functions exposed to the app ---

def summarize_paper(text: str, filename: str) -> str:
    # This function will still prefer DeepSeek if key exists; else fallback
    client = DeepSeekClient()
    if not client.key:
        return extractive_summary(text, max_sentences=6)
    try:
        user_prompt = f"""Summarize the paper {filename} using the constraints:
- Be concise and to-the-point.
- No external knowledge.
- ~160 words max.
TEXT:
{text[:12000]}"""
        return client.chat(SYSTEM_SUMMARY, user_prompt)
    except Exception as e:
        print("DeepSeek call failed (summary):", str(e))
        return extractive_summary(text, max_sentences=6)


def generate_ideas(topic: str, ranked_files: List[str], paper_keypoints: List[str], k_each: int = 10) -> Dict[str, List[str]]:
    """
    Generate ideas grouped as { "easy": [...], "intermediate": [...], "advanced": [...] }
    Each list has exactly k_each items (default 10).
    """
    client = DeepSeekClient()

    # Prepare input for LLM
    items = []
    for fname, kp in zip(ranked_files, paper_keypoints):
        kp_clean = " ".join(kp.splitlines())
        items.append(f"FILE: {fname}\nKEYPOINTS: {kp_clean[:800]}")

    joined = "\n\n".join(items)
    if not joined:
        return heuristic_ideas_json(topic, ranked_files, paper_keypoints, k_each)

    prompt_body = textwrap.shorten(joined, width=12000, placeholder="...")
    topic_line = f"User topic: {topic}" if topic else "User topic: (not provided)"

    user_prompt = f"""{topic_line}

Below are the short keypoints extracted from the uploaded papers:

{prompt_body}

Now, produce exactly three arrays named 'easy', 'intermediate', and 'advanced', each containing exactly {k_each} project ideas (10 by default) following the JSON schema described in the system message. Each idea must be grounded in the listed files and must include motivation, approach, datasets, metrics, and a 6-8 week scope. Return only valid JSON.
"""

    if not client.key:
        return heuristic_ideas_json(topic, ranked_files, paper_keypoints, k_each)

    try:
        # ✅ Call the model first
        raw = client.chat(SYSTEM_IDEAS, user_prompt)

        # ✅ THEN print it safely
        print("\n========== RAW LLM OUTPUT ==========")
        print(raw[:2000])
        print("====================================\n")

        raw_str = raw.strip()
        first = raw_str.find("{")
        last = raw_str.rfind("}")
        candidate = raw_str[first:last+1] if (first != -1 and last != -1 and last > first) else raw_str

        try:
            parsed = json.loads(candidate)

            def normalize_list(lst, difficulty):
                if isinstance(lst, list):
                    out = [json.dumps(x) if not isinstance(x, str) else x.strip() for x in lst]
                    if len(out) < k_each:
                        fill = heuristic_ideas_json(topic, ranked_files, paper_keypoints, k_each)
                        return out + fill.get(difficulty, [])[len(out):k_each]
                    return out[:k_each]
                else:
                    return []

            result = {}
            for difficulty in ("easy", "intermediate", "advanced"):
                lst = parsed.get(difficulty, [])
                result[difficulty] = normalize_list(lst, difficulty)
            return result

        except json.JSONDecodeError:
            print("Failed to parse LLM JSON; raw output head:", raw_str[:1000])
            return heuristic_ideas_json(topic, ranked_files, paper_keypoints, k_each)

    except Exception as e:
        print("DeepSeek call failed (ideas):", str(e))
        return heuristic_ideas_json(topic, ranked_files, paper_keypoints, k_each)
