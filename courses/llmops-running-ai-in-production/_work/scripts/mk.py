import json, re, sys
OUT = "/home/user/wm-content/courses/llmops-running-ai-in-production/_answers/"
# terms the voice may misread; applied to build `say` only when a special term occurs
SPECIAL = [
 ("TTFT","T T F T"),("SLOs","S L Os"),("SLO","S L O"),("SLIs","S L Is"),("SLI","S L I"),("SLA","S L A"),
 ("p95","p ninety-five"),("p50","p fifty"),("p99","p ninety-nine"),("vLLM","v L L M"),("KServe","K Serve"),
 ("KV","K V"),("GDPR","G D P R"),("DPDP","D P D P"),("MCP","M C P"),("OWASP","oh wasp"),("SBOMs","S bombs"),("SBOM","S bomb"),
 ("LiteLLM","Lite L L M"),("llm-d","L L M D"),("HPA","H P A"),("KEDA","keda"),("TTL","T T L"),("EU","E U"),
 ("PyPI","pie P I"),("A/B","A B"),("GenAI","gen A I"),("LLMOps","L L M ops"),("OTel","oh tel"),("qwen","kwen"),("Qwen","Kwen"),
 ("FinOps","fin ops"),("PII","P I I"),("NIST","nist"),("ISO","I S O"),("SGLang","S G lang"),("GKE","G K E"),("FastAPI","fast A P I"),
 ("kubectl","cube control"),("SRE","S R E"),("1.5B","one point five B"),("0.5B","zero point five B"),("RAG","rag"),("NeMo","nemo"),
 ("ClickHouse","click house"),("safetensors","safe tensors"),("IDs","I Ds"),("ID","I D"),("PR","P R"),("UI","U I"),("ASI01","A S I zero one"),("LLM01","L L M zero one"),
]
COMMON = [("LLMs","L L Ms"),("LLM","L L M"),("APIs","A P Is"),("API","A P I"),("AI","A I"),("GPUs","G P Us"),("GPU","G P U"),("JSON","Jason"),("YAML","yammel"),
 ("HTTP","H T T P"),("CPU","C P U"),("SDKs","S D Ks"),("SDK","S D K"),("CI","C I"),("URL","U R L"),("ML","M L"),("CLI","C L I")]
def mksay(text):
    s = text; hit = False
    for a,b in SPECIAL:
        pat = r'(?<![\w.-])'+re.escape(a)+r'(?![\w-])'
        if re.search(pat, s): hit = True; s = re.sub(pat, b, s)
    if not hit: return ""
    for a,b in COMMON:
        s = re.sub(r'(?<![\w.-])'+re.escape(a)+r'(?![\w-])', b, s)
    return s

def build(key, notes, subtitle, lines, scenes, yt, sid):
    tmpl = {s["id"]: s["template"] for s in scenes}
    L = []
    for ln in lines:
        lid, scene, text = ln[0], ln[1], ln[2]
        extra = ln[3] if len(ln) > 3 else {}
        emo = "warm" if tmpl[scene] in ("title","quiz","outro") else "calm"
        say = extra.get("say", mksay(text))
        L.append({"id":lid,"scene":scene,"emo":emo,"text":text,"cap":extra.get("cap",""),"say":say})
    ids = {l["id"]: l for l in L}
    S = []
    probs = []
    for s in scenes:
        cues = []
        for c in s.get("cues", []):
            line, kw = c[0], c[1]
            action = c[2] if len(c) > 2 else ("answer" if s["template"]=="quiz" else "show")
            if line not in ids: probs.append(f"cue line {line} missing")
            elif kw.lower() not in ids[line]["text"].lower(): probs.append(f"keyword {kw!r} not in {line}")
            elif ids[line]["scene"] != s["id"]: probs.append(f"cue {line} not in scene {s['id']}")
            cues.append({"line":line,"keyword":kw,"action":action,"item":-1})
        S.append({"id":s["id"],"template":s["template"],"title":s.get("title",""),"items":s.get("items",[]),
                  "answer":s.get("answer",""),"code":s.get("code",""),"language":s.get("language",""),"cues":cues})
    data = {"notes_md":notes.strip()+"\n","script":{"id":sid,"title":"","subtitle":subtitle,"lines":L},"scenes":S,
            "youtube":yt}
    words = len(" ".join(l["text"] for l in L).split())
    nw = len(re.sub(r"```.*?```","",notes,flags=re.S).split())
    used = {l["scene"] for l in L}
    for s in scenes:
        if s["id"] not in used: probs.append(f"scene {s['id']} unused")
    json.dump(data, open(OUT+f"lesson_{key}.json","w"), ensure_ascii=False, indent=1)
    print(key, "spoken", words, "notes", nw, "lines", len(L), "scenes", len(S), "PROBLEMS:" if probs else "", probs)
