"""Explainable, preliminary text comparison for InventSafe.
Scores are retrieval aids only, never legal patentability opinions.
"""
import re
from collections import Counter

STOP = set('''a an the and or but of to in on for with by from is are was were be been being this that these those it its as at into using use used system method device based include including provides provide enables support supports can may their our your we they which what how'''.split())

def tokens(text):
    return [w for w in re.findall(r"[a-z][a-z0-9-]{2,}", (text or '').lower()) if w not in STOP]

def assess(matches):
    if not matches:
        return {"level":"Low", "risk_percent":0, "similarity":0.0,
                "reason":"No sufficiently relevant records were found in the currently loaded dataset. This is not proof that the invention is new.", "highest":None}
    highest=max(float(x.get('similarity',0) or 0) for x in matches)
    # Transparent screening bands; not patent grant probabilities or legal risk.
    if highest >= 45: level='High'
    elif highest >= 20: level='Medium'
    else: level='Low'
    return {"level":level,"risk_percent":round(highest,1),"similarity":round(highest,1),"highest":highest,
            "reason":f"The closest record has {highest:.1f}% text similarity. The displayed risk band is a preliminary screening indicator based on text relevance only; it is not a probability of patent grant, novelty opinion, or infringement assessment."}

def compare_features(description, record):
    """Return explainable matching and description-only terms for one record."""
    user=tokens(description)
    patent=tokens(' '.join(str(record.get(k,'') or '') for k in ['title','abstract','technology','problem','solution']))
    uc, pc=Counter(user), Counter(patent)
    shared=sorted(set(uc)&set(pc), key=lambda x:(-min(uc[x],pc[x]),x))
    user_only=sorted(set(uc)-set(pc), key=lambda x:(-uc[x],x))
    patent_only=sorted(set(pc)-set(uc), key=lambda x:(-pc[x],x))
    denom=max(1,len(set(user)))
    matched_pct=round(len(set(shared))/denom*100,1)
    difference_pct=round(100-matched_pct,1)
    return {"shared_terms":shared[:18],"user_only_terms":user_only[:18],"patent_only_terms":patent_only[:18],
            "feature_overlap":matched_pct,"difference_indicator":difference_pct}

def feature_notes(description, matches):
    if not matches: return [], tokens(description)[:15]
    all_shared=set()
    for m in matches[:5]: all_shared.update(m.get('matched_terms',[]))
    q=set(tokens(description))
    return sorted(q & all_shared), sorted(q-all_shared)[:15]

def improvement_suggestions(description, matches):
    """Conservative prompts to investigate; never claims a feature is novel."""
    if not matches:
        return ["Review full claims and descriptions in relevant patent databases.",
                "Clarify the technical problem, mechanism, and measurable technical effect.",
                "Document what is technically different and why that difference matters."]
    suggestions=["Check whether your proposed differences are actually absent from the full patent claims, not just the title or abstract.",
                 "Explain the technical effect of each different feature and compare it against the closest records.",
                 "Consider whether the implementation adds measurable improvements in accuracy, safety, cost, speed, or reliability.",
                 "Review combinations of features and relevant earlier publications with a registered patent professional."]
    return suggestions
