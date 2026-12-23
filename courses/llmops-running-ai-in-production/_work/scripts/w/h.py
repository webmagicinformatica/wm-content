import json, re, sys
from pathlib import Path
ANS = Path("/home/user/wm-content/courses/llmops-running-ai-in-production/_answers")
ANS.mkdir(parents=True, exist_ok=True)
PREFIX = "llmops-running-ai-in-production."
SUBS = [
 (r"\bLLMOps\b", "L L M ops"), (r"\bMLOps\b", "M L ops"), (r"\bTTFT\b", "T T F T"),
 (r"\bKV\b", "K V"), (r"\bvLLM\b", "V L L M"), (r"\bSGLang\b", "S G Lang"),
 (r"\bSLOs\b", "S L Os"), (r"\bSLO\b", "S L O"), (r"\bSLA\b", "S L A"), (r"\bSRE\b", "S R E"),
 (r"\bCI\b", "C I"), (r"\bRAG\b", "rag"), (r"\bp50\b", "P fifty"), (r"\bp95\b", "P ninety-five"),
 (r"\bp99\b", "P ninety-nine"), (r"\bFP8\b", "F P eight"), (r"\bINT8\b", "int eight"),
 (r"\bAWQ\b", "A W Q"), (r"\bGPTQ\b", "G P T Q"), (r"\bGGUF\b", "G G U F"), (r"\bLoRA\b", "Laura"),
 (r"\bNIM\b", "nim"), (r"\bFAQ\b", "F A Q"), (r"\bFAQs\b", "F A Qs"), (r"\bQwen\b", "Kwen"),
 (r"\bMCP\b", "M C P"), (r"\bLiteLLM\b", "Lite L L M"), (r"\bpromptfoo\b", "prompt foo"),
 (r"\bPromptfoo\b", "Prompt foo"), (r"\bLangfuse\b", "Lang fuse"), (r"\bDeepEval\b", "Deep Eval"),
 (r"\bFastAPI\b", "Fast A P I"), (r"\bRPM\b", "R P M"), (r"\bTPM\b", "T P M"), (r"\bHPA\b", "H P A"),
 (r"\bTensorRT-LLM\b", "Tensor R T L L M"), (r"\bllm-d\b", "L L M D"), (r"\bGB\b", "gigabytes"),
 (r"\bRadixAttention\b", "Radix Attention"), (r"\bKEDA\b", "Keda"), (r"\bID\b", "I D"), (r"\bIDs\b", "I Ds"),
 (r"\bUX\b", "U X"), (r"\bPII\b", "P I I"), (r"\bTTL\b", "T T L"), (r"\bRetry-After\b", "Retry After"),
 (r"\bOTel\b", "O Tel"), (r"\bCodespace\b", "Code space"), (r"\bCodespaces\b", "Code spaces"),
]
def say_of(text):
    s = text
    for a, b in SUBS:
        s = re.sub(a, b, s)
    return s if s != text else ""

class Lesson:
    def __init__(self, n, sid, subtitle):
        self.key = PREFIX + n; self.n = n; self.sid = sid; self.subtitle = subtitle
        self.lines = []; self.scenes = []
    def l(self, id, scene, text, cap="", say=None):
        assert "!" not in text
        self.lines.append(dict(id=id, scene=scene, emo="", text=text, cap=cap, say=say_of(text) if say is None else say))
    def s(self, id, template, title, items=(), cues=(), answer="", code="", language=""):
        cs = []
        for c in cues:
            c = list(c)
            line, kw = c[0], c[1]
            action = c[2] if len(c) > 2 else ("answer" if template == "quiz" else "show")
            item = c[3] if len(c) > 3 else -1
            cs.append(dict(line=line, keyword=kw, action=action, item=item))
        self.scenes.append(dict(id=id, template=template, title=title, items=list(items), answer=answer, code=code, language=language, cues=cs))
    def save(self, notes, summary, hashtags, tags):
        tmpl = {s["id"]: s["template"] for s in self.scenes}
        texts = {l["id"]: l["text"] for l in self.lines}
        ids = [l["id"] for l in self.lines]; assert len(ids) == len(set(ids)), "dup line ids"
        for l in self.lines:
            assert l["scene"] in tmpl, l["scene"]
            l["emo"] = "warm" if tmpl[l["scene"]] in ("title", "quiz", "outro") else "calm"
        for s in self.scenes:
            for c in s["cues"]:
                t = texts[c["line"]]
                assert re.search(r"\b" + re.escape(c["keyword"].lower()), t.lower()), (c, t)
                assert [l for l in self.lines if l["id"] == c["line"]][0]["scene"] == s["id"], ("cue line not in scene", c)
        order = {l["id"]: i for i, l in enumerate(self.lines)}
        for s in self.scenes:
            prev = (-1, -1)
            for c in s["cues"]:
                t = texts[c["line"]].lower()
                pos = (order[c["line"]], re.search(r"\b" + re.escape(c["keyword"].lower()), t).start())
                assert pos >= prev, ("cue out of order", s["id"], c)
                prev = pos
            n = len(s["items"]) - (1 if s["template"] == "compare" and s["items"] and isinstance(s["items"][0], str) else 0)
            shows = sum(1 for c in s["cues"] if c["action"] == "show")
            if s["template"] in ("bullets", "diagram", "compare", "recap") and shows != n:
                print("WARN cue count", s["id"], shows, "items", n)
        for s in self.scenes:
            if s["template"] != "diagram": continue
            boxes = []
            for it in s["items"]:
                parts = [p.strip() for p in re.split(r"\s*->\s*", it) if p.strip()]
                if len(parts) > 1:
                    m = re.match(r"^(.*?)\s*:\s+(.+)$", parts[-1])
                    if m: parts[-1] = m.group(1)
                for p in parts:
                    if p.lower() not in [b.lower() for b in boxes]: boxes.append(p)
            print("  boxes", s["id"], boxes)
            if len(boxes) > 8: print("WARN >8 boxes", s["id"])
        words = sum(len(l["text"].split()) for l in self.lines)
        strip = re.sub(r"```.*?```", "", notes, flags=re.S)
        nw = len(strip.split())
        for l in self.lines:
            w = len(l["text"].split())
            if w > 45: print("long line", l["id"], w)
        data = dict(notes_md=notes.strip() + "\n", script=dict(id=self.sid, title="", subtitle=self.subtitle, lines=self.lines),
                    scenes=self.scenes, youtube=dict(summary=summary, hashtags=hashtags, tags=tags))
        p = ANS / f"lesson_{self.key}.json"
        p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{self.key}: narration {words} words, {len(self.lines)} lines, {len(self.scenes)} scenes, notes {nw} words")

def quiz(nn, qs):
    p = ANS / f"quiz_{nn}.json"
    p.write_text(json.dumps({"questions": [dict(question=q, options=o, correct_index=c, explanation=e) for q, o, c, e in qs]}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("saved", p.name, len(qs))
