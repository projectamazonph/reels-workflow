#!/usr/bin/env python3
"""Generate SEO metadata for all 192 YouTube videos."""
import json, csv, re
from pathlib import Path

CATALOG = Path("/tmp/youtube-all.json")
OUT_JSON = Path("/storage/emulated/0/Hermes Projects/reels-workflow/output/seo-metadata.json")
OUT_CSV = Path("/storage/emulated/0/Hermes Projects/reels-workflow/output/seo-metadata.csv")
CHAN = "https://youtube.com/@ProjectAmazonPH"

WAVE_T = {1:"PPC Foundations",2:"PPC Optimizations",3:"PPC Advanced",6:"Campaign Management",
    7:"Keyword Strategy",8:"PPC Automation",9:"PPC Analytics",11:"PPC Scaling",
    12:"PPC Troubleshooting",13:"Advanced Strategies",14:"Campaign Types",
    15:"Listing Optimization",16:"Budget Management",17:"Seasonal Strategy",18:"PPC Masterclass"}

WAVE_KW = {1:["amazon ppc basics","ppc for beginners"],2:["ppc optimization","bid management"],
    3:["advanced ppc","ppc strategy"],6:["campaign management","ad spend"],
    7:["keyword research","search terms"],8:["ppc automation","automated bids"],
    9:["ppc analytics","metrics"],11:["scale ppc","ppc growth"],
    12:["ppc troubleshooting","fix acos"],13:["advanced ppc tactics","ppc mastery"],
    14:["campaign types","sponsored products"],15:["listing optimization","amazon seo"],
    16:["ppc budget","profitability"],17:["seasonal ppc","q4 advertising"],
    18:["ppc masterclass","pro tips"]}

BASE_KW = ["amazon ppc","ppc advertising","amazon ads","campaign optimization",
    "acos","keyword research","amazon advertising","ppc tips","amazon seller",
    "project amazon ph","filipino va training","ppc specialist"]

def cls(v):
    t = v["title"].lower()
    r = {"video_id":v["videoId"],"original_title":v["title"],"date":v["publishedAt"][:10],
         "category":"General","wave":None,"session":None,"elite_tier":None}
    wm = re.search(r"wave\s*[-.]?\s*(\d+)",t)
    sm = re.search(r"session\s*[-.]?\s*(\d+)",t)
    if wm:
        w=int(wm.group(1))
        r.update(category="Wave Training",wave=w,session=int(sm.group(1)) if sm else None)
        r["topic"]=WAVE_T.get(w,f"Wave {w}")
        r["kw_extra"]=WAVE_KW.get(w,[f"wave {w}"])
    elif "elite" in t:
        tm = re.search(r"elite\s*[-.]?\s*(\w+)",t)
        tier = "PPC" if "ppc" in t else (tm.group(1) if tm else "General")
        r.update(category="Elite Program",elite_tier=tier,topic=f"Elite {tier}")
        r["kw_extra"]=[f"elite {tier} amazon","advanced ppc course"]
    elif "1 on 1" in t or "one on one" in t:
        nm = re.search(r"with\s+(\w+)",v["title"],re.I)
        r.update(category="1-on-1 Coaching",topic=f"Coaching with {nm.group(1) if nm else 'Student'}")
        r["kw_extra"]=["amazon coaching","ppc coaching"]
    elif "sponsored" in t:
        ad = "Display" if "display" in t else ("Brands" if "brand" in t else "Products")
        r.update(category="Sponsored Ads",topic=f"Sponsored {ad}")
        r["kw_extra"]=[f"sponsored {ad.lower()}","amazon sponsored ads"]
    elif any(w in t for w in ["ppc","campaign","keyword","bulk file","teikametrics","auction"]):
        r.update(category="PPC Strategy",topic="PPC Strategy")
        r["kw_extra"]=["amazon ppc strategy","campaign tips"]
    else:
        r.update(topic="Amazon Selling")
        r["kw_extra"]=["amazon seller","ecommerce"]
    return r

def mk_title(m):
    c,w,s,e = m["category"],m.get("wave"),m.get("session"),m.get("elite_tier")
    tp = m.get("topic","Training")
    if c=="Wave Training": t=f"Amazon PPC Wave {w} Session {s or ''} - {tp} | Project Amazon PH"
    elif c=="Elite Program": t=f"Elite {e or 'PPC'} - {tp} | Project Amazon PH"
    elif c=="1-on-1 Coaching": t=f"{tp} - Amazon PPC | Project Amazon PH"
    elif c=="Sponsored Ads": t=f"{tp} Training - Amazon PPC | Project Amazon PH"
    else:
        orig=re.sub(r"\s+ "," ",m["original_title"]).strip()
        t=f"{orig} | Project Amazon PH"
    return t[:70]

def mk_desc(m):
    c=m["category"]; tp=m.get("topic","Training"); w=m.get("wave"); s=m.get("session")
    kw=m.get("kw_extra",[])
    if c=="Wave Training":
        hook=f"Wave {w} Session {s or '?'} of our Amazon PPC Foundation Series."
        body=f"This session covers {tp.lower()} — essential knowledge for every Amazon seller and PPC Specialist."
    elif c=="Elite Program":
        hook="Elite-level training for experienced Amazon sellers."
        body=f"Advanced {tp.lower()} strategies that separate top performers from the rest."
    elif c=="1-on-1 Coaching":
        hook="Real coaching session reviewing and optimizing an Amazon PPC account."
        body="Learn practical strategies from a live account review."
    elif c=="Sponsored Ads":
        hook=f"Complete training on {tp.lower()}."
        body="Master Amazon's advertising platforms with this in-depth guide."
    else:
        hook=f"Training from Project Amazon PH."
        body=f"Covers {tp.lower()} for Amazon sellers."

    kw_str=", ".join(kw[:5]) if kw else "amazon ppc"
    return f"""{hook} {body}

What You'll Learn:
- Core concepts of {tp.lower()}
- Step-by-step implementation strategies
- Common mistakes to avoid
- Real-world examples and case studies
- Action items you can apply immediately

Timestamps:
0:00 - Introduction
3:00 - Core Concepts
15:00 - Practical Implementation
30:00 - Case Studies & Examples
45:00 - Q&A and Action Items

---

Subscribe for more Amazon PPC training: {CHAN}

About Project Amazon PH:
We train Filipino Virtual Assistants to become world-class Amazon PPC Specialists. Our program covers everything from PPC basics to advanced campaign management.

Who This Is For:
- Amazon Sellers looking to improve PPC performance
- Virtual As

Keywords: {kw_str}"""

def mk_tags(m):
    kw = m.get("kw_extra",[])
    tags = ["amazon ppc","ppc advertising","amazon ads"] + kw
    if m.get("wave"): tags.append(f"wave {m['wave']}")
    if m.get("session"): tags.append(f"session {m['session']}")
    tags.extend(["project amazon ph","filipino va","amazon seller training"])
    seen=set(); out=[]
    for t in tags:
        tl=t.lower().strip()
        if tl not in seen: seen.add(tl); out.append(t)
    return out[:15]

def mk_playlist(m):
    c=m["category"]; w=m.get("wave"); e=m.get("elite_tier")
    if c=="Wave Training": return f"Wave {w} Training"
    elif c=="Elite Program": return f"Elite Program"
    elif c=="1-on-1 Coaching": return "1-on-1 Coaching"
    elif c=="Sponsored Ads": return "Sponsored Ads Training"
    elif c=="PPC Strategy": return "PPC Strategy & Tips"
    return "Other Training"

# Main
with open(CATALOG) as f: data=json.load(f)
videos=data["videos"]
results=[]
for v in videos:
    m=cls(v)
    entry={
        "video_id":m["video_id"],"original_title":m["original_title"],"date":m["date"],
        "category":m["category"],"wave":m.get("wave"),"session":m.get("session"),
        "elite_tier":m.get("elite_tier"),"topic":m.get("topic",""),
        "seo_title":mk_title(m),"seo_description":mk_desc(m),
        "tags":mk_tags(m),"playlist":mk_playlist(m)
    }
    results.append(entry)

# Write JSON
OUT_JSON.parent.mkdir(parents=True,exist_ok=True)
with open(OUT_JSON,"w") as f: json.dump({"total":len(results),"videos":results},f,indent=2)

# Write CSV
with open(OUT_CSV,"w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["video_id","original_title","seo_title","seo_description","tags","category","playlist"])
    for r in results:
        w.writerow([r["video_id"],r["original_title"],r["seo_title"],
                     r["seo_description"]," | ".join(r["tags"]),r["category"],r["playlist"]])

print(f"Done: {len(results)} videos")
print(f"JSON: {OUT_JSON}")
print(f"CSV: {OUT_CSV}")

# Stats
from collections import Counter
cats=Counter(r["category"] for r in results)
for c,n in cats.most_common(): print(f"  {c}: {n}")
