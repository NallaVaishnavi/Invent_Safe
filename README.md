# InventSafe – Invention Discovery & Patent Awareness

A Streamlit application that searches the local patent research dataset, supports microphone speech-to-text, compares the user's invention description with retrieved patent records, saves ideas, and creates a PDF report.

## Features
- Large InventSafe homepage with a prominent invention search.
- Voice-to-text input through the browser microphone; recognized text is placed in the description field for editing.
- Local patent search using TF-IDF over title, abstract, technology, problem, solution, and verification notes.
- Related patent records with publication details and source links.
- Per-record deep comparison: shared terms, description-only terms, record-only terms, feature-overlap indicator, and improvement questions.
- Similarity percentage and preliminary Low / Medium / High screening band.
- Public disclosure awareness, India patent filing guide, PCT awareness, saved ideas, CSV/XLSX uploads, PDF report.
- SQLite storage for saved ideas.

## Important dataset status
The included CSV contains **20 rows**, not 500. Several rows have blank patent titles and/or technical descriptions. InventSafe will use the fields that are actually present and will not invent missing details. The app supports importing additional CSV/XLSX files from the Discover page. A 500-record dataset must be separately collected and verified; this package does not claim to contain 500 records or a live connection to all patent offices.

## Run on Windows
Recommended: Python 3.10–3.12.

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

Keep the PowerShell terminal open while using the app. Open the Local URL shown by Streamlit (normally http://localhost:8501). To stop the server, press Ctrl+C in that terminal.

If PowerShell blocks environment activation:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Voice input
Click Start recording, allow microphone access, speak clearly, then stop recording. The recognized text is inserted into the description field and can be edited before searching. Speech recognition support depends on the browser and device; use Chrome or Edge and an internet connection for best compatibility.

## Add your 500-record dataset
1. Prepare a CSV or Excel file with, at minimum, a publication number and title. Abstract, applicant, inventor, country, filing/publication dates, technology, problem, solution, and source URL improve comparisons.
2. Open InventSafe → Discover → Add your patent research database.
3. Upload the CSV/XLSX file and click Save uploaded datasets.
4. Search again. Duplicate publication numbers are merged.

The current sample CSV has 20 rows and some incomplete fields. Do not interpret incomplete records as full patent disclosures.

## What percentages mean
- **Text similarity**: TF-IDF ranking of the user's wording against text available in a record.
- **Feature overlap**: share of distinct meaningful words in the user's description that also occur in the selected record's available text. This is a term-overlap indicator, not semantic claim analysis.
- **Difference indicator**: remaining share of the user's description terms not identified in the selected record's text. It does not prove novelty.
- **Risk band**: preliminary screening band derived from the highest text similarity. It is not the chance of receiving a patent, a legal novelty opinion, or an infringement assessment.

A missing match means only that no sufficiently relevant match was found in the currently loaded dataset. It does not prove that no similar patent exists elsewhere.

## Official resources
- IP India: https://ipindia.gov.in/
- IP India e-filing: https://ipronline.ipindia.gov.in/
- WIPO PCT: https://www.wipo.int/pct/en/
- WIPO PATENTSCOPE: https://patentscope.wipo.int/
- Espacenet: https://worldwide.espacenet.com/
- Google Patents: https://patents.google.com/

A PCT application is an international filing route, not a single worldwide patent. Patentability and disclosure consequences depend on the full claims, prior art, dates, and jurisdiction. Consult a registered patent professional.
