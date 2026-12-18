import os, re, html
from pathlib import Path
from urllib.parse import quote_plus
import pandas as pd
from dotenv import load_dotenv
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
DEFAULT_DATA = DATA_DIR / "InventSafe_Patent_Research_Dataset_21.csv"
load_dotenv(ROOT / ".env")

ALIASES = {
    "id": ["id", "patent id", "record id"],
    "publication_number": ["publication number", "publication no", "patent number", "publication id", "patent id"],
    "applicant": ["applicant", "assignee", "owner", "organization", "patent owner"],
    "inventor": ["inventor", "inventor name", "author", "author name", "inventors"],
    "country": ["country", "jurisdiction", "publication country"],
    "filing_date": ["filing date", "application date"],
    "publication_date": ["publication date", "published date", "publication year"],
    "status": ["patent status", "status", "legal status"],
    "title": ["patent title", "title", "invention title"],
    "abstract": ["abstract", "summary"],
    "technology": ["technology / domain", "technology", "domain", "category"],
    "problem": ["problem addressed", "problem"],
    "solution": ["proposed solution", "solution"],
    "data_type": ["data type", "record type"],
    "source": ["source url", "source", "url", "link"],
    "notes": ["verification notes", "source note", "notes", "note"]
}

def clean(v):
    if pd.isna(v): return ""
    return str(v).strip()

def normalize_record(row):
    keys={str(k).strip().lower():k for k in row.index}
    out={}
    for target, names in ALIASES.items():
        val=""
        for name in names:
            if name in keys:
                val=clean(row[keys[name]])
                if val: break
        out[target]=val
    pub=out['publication_number']
    if not out['country']:
        m=re.match(r"([A-Za-z]{2})", pub)
        out['country']=m.group(1).upper() if m else "Not specified"
    if out['country'].upper() in ("IN","INDIA"): out['country_label']="India"
    elif out['country'] and out['country']!="Not specified": out['country_label']=out['country'].upper()
    else: out['country_label']="Not specified"
    if not out['source'] and pub:
        out['source']=f"https://patents.google.com/patent/{quote_plus(pub)}/en"
    return out

def load_records(extra_files=None):
    frames=[]
    if DEFAULT_DATA.exists():
        try: frames.append(pd.read_csv(DEFAULT_DATA, dtype=str).fillna(""))
        except Exception: pass
    # Also load files deliberately placed in data/uploads.
    upload_dir=DATA_DIR/'uploads'
    if upload_dir.exists():
        for p in list(upload_dir.glob('*.csv'))+list(upload_dir.glob('*.xlsx')):
            try: frames.append(pd.read_csv(p,dtype=str).fillna("") if p.suffix.lower()=='.csv' else pd.read_excel(p,dtype=str).fillna(""))
            except Exception: pass
    if extra_files:
        for f in extra_files:
            try:
                if f.name.lower().endswith('.csv'): frames.append(pd.read_csv(f,dtype=str).fillna(""))
                elif f.name.lower().endswith(('.xlsx','.xls')): frames.append(pd.read_excel(f,dtype=str).fillna(""))
            except Exception: continue
    if not frames: return []
    df=pd.concat(frames,ignore_index=True,sort=False).fillna("")
    records=[normalize_record(r) for _,r in df.iterrows()]
    # De-duplicate on publication number; retain first non-empty field values.
    merged={}
    for r in records:
        key=(r.get('publication_number') or r.get('title','')+r.get('applicant','')).strip().lower()
        if not key: continue
        if key not in merged: merged[key]=r
        else:
            for k,v in r.items():
                if not merged[key].get(k) and v: merged[key][k]=v
    return list(merged.values())

def _doc(r):
    return " ".join(r.get(k,"") for k in ["title","abstract","technology","problem","solution","notes"]).strip()

def search_local(description, records, limit=15):
    if not description.strip() or not records: return []
    docs=[_doc(r) for r in records]
    valid=[i for i,d in enumerate(docs) if d]
    if not valid: return []
    try:
        vec=TfidfVectorizer(stop_words='english',ngram_range=(1,2),sublinear_tf=True,max_features=30000)
        mat=vec.fit_transform([description]+[docs[i] for i in valid])
        scores=cosine_similarity(mat[0:1],mat[1:]).ravel()
    except ValueError: return []
    out=[]
    q=set(re.findall(r"[a-z0-9]+",description.lower()))
    for idx,score in zip(valid,scores):
        r=records[idx].copy(); text=docs[idx].lower()
        overlap=sorted(t for t in q if len(t)>2 and t in text)
        # Keep score as a retrieval ranking signal, not a probability of patentability.
        r['similarity']=round(float(score)*100,1)
        r['matched_terms']=overlap[:12]
        title=r.get('title','')
        r['match_type']='Title/abstract match' if title and any(t in title.lower() for t in overlap) else 'Related technical match'
        out.append(r)
    return sorted(out,key=lambda x:x['similarity'],reverse=True)[:limit]

def google_patents_url(query, india=False):
    q=quote_plus(query.strip())
    return f"https://patents.google.com/?q={q}" + ("&country=IN" if india else "")
