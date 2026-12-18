import streamlit as st
from pathlib import Path
from datetime import date
import html

from streamlit_mic_recorder import speech_to_text
from patent_search import load_records, search_local, google_patents_url
from analysis import assess, compare_features, improvement_suggestions
from storage import save_idea, list_ideas, delete_idea
from report import build_report

st.set_page_config(page_title='InventSafe | Invention Discovery', page_icon='💡', layout='wide', initial_sidebar_state='collapsed')

# ---------- Visual system ----------
st.markdown(r'''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
:root{--ink:#14243b;--muted:#64748b;--blue:#315be8;--cyan:#14b8a6;--line:#e5eaf2;--paper:#f5f7fb}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(circle at 8% 0%,#eaf0ff 0,transparent 28%),linear-gradient(180deg,#f8faff 0%,#f4f7fb 100%);color:var(--ink)}
.block-container{max-width:1320px;padding-top:1.2rem;padding-bottom:3rem}
header[data-testid="stHeader"]{background:transparent}
.brandbar{display:flex;align-items:center;gap:14px;padding:10px 2px 18px;border-bottom:1px solid #e5eaf2;margin-bottom:18px}
.brandmark{width:54px;height:54px;border-radius:17px;background:linear-gradient(140deg,#315be8,#16b8a6);display:flex;align-items:center;justify-content:center;color:white;font-size:29px;box-shadow:0 10px 24px #315be833}
.brandname{font:800 28px 'Manrope',sans-serif;letter-spacing:-1px;color:#14243b}.brandtag{color:#718096;font-size:12px;margin-top:1px}
.hero{position:relative;overflow:hidden;border-radius:28px;padding:42px 44px;background:linear-gradient(118deg,#142a50 0%,#234b91 58%,#2867a6 100%);color:white;box-shadow:0 22px 48px #1c3d7025;margin:12px 0 26px}
.hero:after{content:'✦';position:absolute;right:7%;top:0;font-size:170px;color:#ffffff12;transform:rotate(12deg)}
.hero-kicker{font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#b9d3ff;font-weight:800}
.hero h1{font:800 clamp(30px,4vw,48px) 'Manrope',sans-serif;line-height:1.12;color:white;margin:12px 0 12px;max-width:720px;letter-spacing:-1.5px}
.hero p{color:#e1eaff;font-size:16px;max-width:690px;line-height:1.65;margin:0}
.section-title{font:800 24px 'Manrope',sans-serif;color:#172b4d;margin:22px 0 4px}
.section-sub{color:#718096;font-size:14px;margin-bottom:16px}
.feature-card{background:white;border:1px solid #e7ecf4;border-radius:20px;padding:23px 18px;text-align:center;min-height:160px;box-shadow:0 7px 22px #1c35590a}
.feature-icon{width:62px;height:62px;border-radius:19px;margin:0 auto 13px;display:flex;align-items:center;justify-content:center;font-size:31px;background:#edf3ff}
.feature-title{font:800 16px 'Manrope',sans-serif;color:#1d3152;margin-bottom:5px}
.feature-desc{font-size:12px;color:#77859a;line-height:1.5}
div.stButton>button{border-radius:13px;border:1px solid #dce4f0;background:white;color:#1c3152;font-weight:700;min-height:46px;transition:all .18s ease;box-shadow:0 4px 12px #1d35590a}
div.stButton>button:hover{border-color:#315be8;color:#315be8;box-shadow:0 8px 20px #315be81c;transform:translateY(-1px)}
div.stButton>button[kind="primary"]{background:linear-gradient(110deg,#315be8,#4778f5);color:white;border:0;box-shadow:0 9px 22px #315be83b}
.stTextInput input,.stTextArea textarea,.stDateInput input{border-radius:13px!important;border:1px solid #dce4f0!important;background:#fff!important}
.stTextArea textarea{line-height:1.6}
[data-testid="stMetric"]{background:#fff;border:1px solid #e7ecf4;padding:16px 18px;border-radius:17px;box-shadow:0 5px 18px #1d355908}
[data-testid="stMetricLabel"]{color:#718096}
[data-testid="stMetricValue"]{font-family:'Manrope',sans-serif;color:#172b4d}
div[data-testid="stExpander"]{border:1px solid #e4eaf3;border-radius:15px;background:#fff}
.stTabs [data-baseweb="tab-list"]{gap:8px}.stTabs [data-baseweb="tab"]{border-radius:10px 10px 0 0;padding:10px 16px}
.result-card{background:#fff;border:1px solid #e5eaf2;border-radius:17px;padding:20px;margin:12px 0;box-shadow:0 6px 20px #1d355908}
.pill{display:inline-block;padding:5px 10px;border-radius:30px;font-size:11px;font-weight:800;background:#edf3ff;color:#315be8;margin-right:5px}
.risk-low{background:#e8f8ef;color:#13834b}.risk-medium{background:#fff5df;color:#a66a00}.risk-high{background:#ffeded;color:#c23b3b}
.compare-good{background:#ecfdf5;border:1px solid #b8efd0;border-radius:14px;padding:15px}
.compare-diff{background:#eff6ff;border:1px solid #c9dcff;border-radius:14px;padding:15px}
.footer{border-top:1px solid #e4eaf2;margin-top:35px;padding-top:18px;color:#8290a3;font-size:11px;line-height:1.6}
small,.stCaption{color:#75849a}
</style>''', unsafe_allow_html=True)

if 'page' not in st.session_state: st.session_state.page='Home'
if 'description' not in st.session_state: st.session_state.description=''
if 'idea_name' not in st.session_state: st.session_state.idea_name=''
if 'matches' not in st.session_state: st.session_state.matches=[]
if 'searched' not in st.session_state: st.session_state.searched=False
if 'disclosure_choice' not in st.session_state: st.session_state.disclosure_choice='Not disclosed yet'

records=load_records()

def go(page):
    st.session_state.page=page
    st.rerun()

def header():
    st.markdown('''<div class="brandbar"><div class="brandmark">💡</div><div><div class="brandname">InventSafe</div><div class="brandtag">INVENTION DISCOVERY · PATENT AWARENESS · SMART COMPARISON</div></div></div>''',unsafe_allow_html=True)
    nav=st.columns([1,1,1,1,1,1])
    for col,label,icon in zip(nav,['Home','Discover','My Ideas','Patent Guide','Disclosure','PCT Guide'],['⌂','⌕','▣','⚖','◷','◎']):
        with col:
            if st.button(f'{icon}  {label}',key=f'nav_{label}',use_container_width=True): go(label)

def feature_card(col, icon, title, desc, page):
    with col:
        st.markdown(
            f'<div class="feature-card">'
            f'<div class="feature-icon">{icon}</div>'
            f'<div class="feature-title">{title}</div>'
            f'<div class="feature-desc">{desc}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        if st.button(
            f'Open {title} →',
            key=f'card_{title}_{page}',
            use_container_width=True
        ):
            go(page)

def do_patent_search():
    desc=st.session_state.description.strip()
    if len(desc)<12:
        st.warning('Please enter a little more detail about how your invention works.')
        return
    st.session_state.matches=search_local(desc,records,limit=20)
    st.session_state.searched=True
    st.session_state.last_search_name=st.session_state.idea_name.strip() or 'Untitled invention'

header()
page=st.session_state.page

if page=='Home':
    st.markdown('''<div class="hero"><div class="hero-kicker">A smarter first step for inventors</div><h1>Before you build it,<br>discover what already exists.</h1><p>Explore related patent records, understand matching and different features, and learn how invention protection works — all in one place.</p></div>''',unsafe_allow_html=True)
    st.markdown('<div class="section-title">Start with your invention</div><div class="section-sub">Type your idea or speak it. InventSafe will compare it with the patent records currently in your database.</div>',unsafe_allow_html=True)
    with st.container(border=True):
        st.text_input('Invention name',key='idea_name',placeholder='e.g. Smart wearable health monitoring system')
        st.markdown('**Describe how your invention works**')
        st.caption('Include the problem, how your solution works, important components, and what makes it different.')
        spoken=speech_to_text(language='en',start_prompt='🎙️ Start recording',stop_prompt='⏹ Stop recording',just_once=True,key='voice_home')
        if spoken:
            existing=st.session_state.description.strip()
            st.session_state.description=(existing+' '+spoken).strip()
            st.success('Voice transcription added to your description. You can edit the text below.')
        st.text_area('Invention description',key='description',height=170,placeholder='Explain the problem, technical method, components, and key features of your invention...')
        st.caption('🎙️ Voice input uses your browser microphone. Allow microphone permission when prompted. Speech recognition availability depends on your browser/device.')
        if st.button('🔎  Discover Existing Patents',type='primary',use_container_width=True):
            do_patent_search()
            if st.session_state.searched: go('Discover')
    st.markdown('<div class="section-title">Explore InventSafe</div><div class="section-sub">Choose a workspace to continue.</div>',unsafe_allow_html=True)
    c=st.columns(3)
    feature_card(c[0],'🔍','Patent Discovery','Search your idea against the loaded patent database.','Discover')
    feature_card(c[1],'🧬','Deep Comparison','See exactly which features match and which differ.','Discover')
    feature_card(c[2],'📊','Similarity & Risk','Review similarity scores and preliminary risk signals.','Discover')
    c=st.columns(3)
    feature_card(c[0],'🛡️','Patent Protection','Learn the basic steps for applying in India.','Patent Guide')
    feature_card(c[1],'🌐','PCT & Global','Understand international patent filing routes.','PCT Guide')
    feature_card(c[2],'📅','Disclosure Check','Record when and where you shared your idea.','Disclosure')

elif page=='Discover':
    st.markdown('<div class="hero"><div class="hero-kicker">Patent intelligence workspace</div><h1>Discover. Compare. Understand.</h1><p>Search the loaded dataset and inspect the strongest related records in detail.</p></div>',unsafe_allow_html=True)
    with st.container(border=True):
        st.text_input('Invention name',key='idea_name',placeholder='Name your invention')
        spoken=speech_to_text(language='en',start_prompt='🎙️ Start recording',stop_prompt='⏹ Stop recording',just_once=True,key='voice_discover')
        if spoken:
            st.session_state.description=(st.session_state.description+' '+spoken).strip()
            st.success('Transcription added. Review and edit your description.')
        st.text_area('Invention description',key='description',height=155,placeholder='Describe your invention in detail...')
        if st.button('Search patent database',type='primary',use_container_width=True): do_patent_search()
    st.caption(f'{len(records)} patent records are currently loaded from the supplied local dataset and saved uploads. This is not a complete worldwide patent database.')
    if st.session_state.searched:
        matches=st.session_state.matches
        assessment=assess(matches)
        top=assessment['similarity']
        a,b,c=st.columns(3)
        a.metric('Related records found',len(matches))
        b.metric('Highest similarity',f'{top:.1f}%')
        c.metric('Preliminary risk',assessment['level'])
        risk_class={'Low':'risk-low','Medium':'risk-medium','High':'risk-high'}[assessment['level']]
        st.markdown(
        f'<span class="pill {risk_class}">{assessment["level"].upper()} RISK · {assessment["risk_percent"]:.1f}%</span>'
        f'<span class="pill">SIMILARITY {top:.1f}%</span>'
        f'<span class="pill">TEXTUAL DIFFERENCE INDICATOR {100-top:.1f}%</span>',
        unsafe_allow_html=True
        )
        st.info(assessment['reason'])
        st.caption('Risk bands used in this prototype: Low = below 20%, Medium = 20% to below 45%, High = 45% or above. The risk percentage mirrors the highest text-similarity score as a screening signal; it is not a chance of patent grant. The difference indicator is a text-score complement, not a legal novelty percentage.')
        if not matches:
            st.warning('No matching records found in the available database. This does not prove that no similar patent exists elsewhere.')
        else:
            st.markdown('<div class="section-title">Related patent records</div><div class="section-sub">Open each record to inspect its details, similarities, differences, and possible improvement questions.</div>',unsafe_allow_html=True)
            for idx,m in enumerate(matches,1):
                title=m.get('title') or 'Patent title not available in supplied dataset'
                with st.expander(f'{idx}. {title}  ·  {m.get("similarity",0):.1f}% similarity',expanded=(idx==1)):
                    x,y,z=st.columns(3)
                    x.metric('Text similarity',f'{m.get("similarity",0):.1f}%')
                    y.metric('Feature overlap',f'{compare_features(st.session_state.description,m)["feature_overlap"]:.1f}%')
                    z.metric('Difference indicator',f'{compare_features(st.session_state.description,m)["difference_indicator"]:.1f}%')
                    st.write(f'**Publication number:** {m.get("publication_number") or "Not listed"}')
                    st.write(f'**Applicant:** {m.get("applicant") or "Not listed"}  ·  **Inventor:** {m.get("inventor") or "Not available in dataset"}')
                    st.write(f'**Country:** {m.get("country_label","Not specified")}  ·  **Publication date:** {m.get("publication_date") or "Not listed"}  ·  **Status:** {m.get("status") or "Not confirmed"}')
                    st.write(f'**Technology:** {m.get("technology") or "Not specified"}')
                    if m.get('abstract'): st.write('**Abstract:** '+m['abstract'])
                    if m.get('problem'): st.write('**Problem addressed:** '+m['problem'])
                    if m.get('solution'): st.write('**Proposed solution:** '+m['solution'])
                    cmp=compare_features(st.session_state.description,m)
                    st.markdown('#### Where your project is similar')
                    if cmp['shared_terms']:
                        st.markdown('<div class="compare-good"><b>Terms / technical concepts appearing in both descriptions</b><br>'+', '.join(html.escape(t) for t in cmp['shared_terms'])+'</div>',unsafe_allow_html=True)
                        st.caption('These are shared text concepts. Confirm the actual function and technical context by reading the full patent document and claims.')
                    else: st.info('No clear shared technical terms were identified in the available text fields.')
                    st.markdown('#### Where your project appears different')
                    d1,d2=st.columns(2)
                    with d1:
                        st.markdown('**In your description, not identified in this record**')
                        st.markdown('<div class="compare-diff">'+(', '.join(html.escape(t) for t in cmp['user_only_terms']) or 'No distinct terms found')+'</div>',unsafe_allow_html=True)
                    with d2:
                        st.markdown('**In this patent record, not identified in your description**')
                        st.markdown('<div class="compare-diff">'+(', '.join(html.escape(t) for t in cmp['patent_only_terms']) or 'No distinct terms found')+'</div>',unsafe_allow_html=True)
                    st.caption('“Not identified” means absent from the text available to this comparison, not proven absent from the full invention or patent claims.')
                    st.markdown('#### Feature-by-feature interpretation')
                    st.write(f'- Shared-term overlap in your description: **{cmp["feature_overlap"]:.1f}%**')
                    st.write(f'- Description-only term indicator: **{cmp["difference_indicator"]:.1f}%**')
                    st.markdown('#### Possible improvements to investigate')
                    for idea in improvement_suggestions(st.session_state.description,[m]): st.markdown('- '+idea)
                    if m.get('source'): st.markdown(f'[Open original patent source ↗]({m["source"]})')
        st.markdown('<div class="section-title">Next steps</div>',unsafe_allow_html=True)
        with st.expander('Search official patent databases'):
            st.markdown(f'- [Google Patents – worldwide]({google_patents_url(st.session_state.description)})')
            st.markdown(f'- [Google Patents – India]({google_patents_url(st.session_state.description,True)})')
            st.markdown('- [IP India Public Search](https://ipsearch.ipindia.gov.in/PublicSearch)')
            st.markdown('- [WIPO PATENTSCOPE](https://patentscope.wipo.int/)')
            st.markdown('- [Espacenet](https://worldwide.espacenet.com/)')
        if st.button('Save this invention to My Ideas'): save_idea(st.session_state.idea_name or 'Untitled invention',st.session_state.description); st.success('Saved successfully.')
        pdf=build_report(st.session_state.idea_name or 'Untitled invention',st.session_state.description,matches,assessment)
        st.download_button('⬇ Download detailed PDF report',pdf,file_name='InventSafe_Comparison_Report.pdf',mime='application/pdf',use_container_width=True)
    st.markdown('#### Add your patent research database')
    st.write('Upload your collected CSV or Excel patent records. InventSafe will include them in future searches and remove duplicate publication numbers.')
    uploads=st.file_uploader('Upload patent dataset files',type=['csv','xlsx','xls'],accept_multiple_files=True)
    if uploads and st.button('Save uploaded datasets'):
        folder=Path(__file__).parent/'data'/'uploads'; folder.mkdir(parents=True,exist_ok=True)
        for f in uploads: (folder/f.name).write_bytes(f.getvalue())
        st.success('Datasets saved. Refreshing the records now.'); st.rerun()

elif page=='Disclosure':
    st.markdown('<div class="hero"><div class="hero-kicker">Protect your timing</div><h1>Public disclosure assessment</h1><p>Record whether, where, and when you first shared enabling details of your invention.</p></div>',unsafe_allow_html=True)
    choice=st.radio('Have you disclosed your invention publicly?', ['Not disclosed yet','Yes, I have shared it','I am not sure'],horizontal=True,key='disclosure_choice')
    if choice=='Yes, I have shared it':
        when=st.date_input('Approximate first public disclosure date',value=date.today(),max_value=date.today())
        where=st.selectbox('Where did you share it?', ['Social media / website','YouTube / public video','Competition / exhibition','Conference / presentation','Published paper / article','Other'])
        details=st.text_area('What information was made public? (optional)',placeholder='Was it only a general idea, or did it include technical details, drawings, or a working demonstration?')
        st.warning(f'You recorded a possible public disclosure on {when.strftime("%d %b %Y")} via {where}. Patent grace periods and exceptions vary by country and circumstances. Get advice promptly from a registered patent professional.')
    elif choice=='Not disclosed yet': st.success('Good time to seek advice before sharing technical details publicly. Consider keeping the invention confidential while assessing filing options.')
    else: st.info('Try to identify the earliest date, platform, audience, and exact technical details that became public. Save screenshots or copies if available.')
    st.markdown('**Remember:** disclosure consequences depend on jurisdiction, timing, content, and applicable exceptions. Do not assume a universal 3- or 6-month grace period.')

elif page=='Patent Guide':
    st.markdown('<div class="hero"><div class="hero-kicker">India patent awareness</div><h1>How to apply for a patent in India</h1><p>A practical overview of the usual stages. Confirm the latest requirements and fees on the official IP India portal.</p></div>',unsafe_allow_html=True)
    steps=[('1. Check patent eligibility','An invention generally needs to be new, involve an inventive step, be capable of industrial application, and not fall within statutory exclusions.'),('2. Search existing inventions','Search IP India, Google Patents, WIPO PATENTSCOPE, and Espacenet. Review full documents and claims, not just titles.'),('3. Prepare the specification','Prepare a provisional or complete specification, with clear technical description, claims, abstract, and drawings where needed.'),('4. File the application','Create an account on the official IP India e-filing portal, complete the applicable forms, upload documents, digitally sign, and pay the applicable fee.'),('5. Publication and examination','The application is ordinarily published; examination requires the appropriate request. Respond to examination objections within the prescribed timelines.'),('6. Grant and maintenance','If statutory requirements are met and objections are resolved, the patent may be granted. Renewal/maintenance requirements apply.')]
    for title,body in steps:
        with st.expander(title,expanded=False): st.write(body)
    st.info('If a provisional specification is filed, the complete specification is generally due within 12 months. Do not miss the deadline.')
    st.markdown('- [IP India – Patent filing process](https://ipindia.gov.in/patent-application-process.htm)')
    st.markdown('- [IP India – e-filing portal](https://ipronline.ipindia.gov.in/)')
    st.markdown('- [IP India – Patent forms and fees](https://ipindia.gov.in/)')
    st.caption('This is general legal awareness, not legal advice. Consider a registered patent agent for drafting claims and responding to objections.')

elif page=='PCT Guide':
    st.markdown('<div class="hero"><div class="hero-kicker">International filing awareness</div><h1>Explore the PCT route</h1><p>The Patent Cooperation Treaty can simplify the process of seeking protection in multiple countries.</p></div>',unsafe_allow_html=True)
    st.markdown('### What the PCT does')
    st.write('A PCT application creates a coordinated international filing route, with an international search and later national or regional phase steps. It does not create a single worldwide patent.')
    st.markdown('### Key points to understand')
    st.markdown('- A PCT application is commonly filed within 12 months of the earliest priority filing when claiming that priority.')
    st.markdown('- National phase deadlines vary by jurisdiction; many are around 30 months, while India generally uses a 31-month deadline from the priority date under its applicable rules.')
    st.markdown('- Each national or regional patent office decides whether to grant protection under its own law.')
    st.warning('PCT filing does not guarantee patent grant or worldwide coverage. Confirm deadlines with WIPO or a qualified patent professional.')
    st.markdown('- [WIPO – PCT overview](https://www.wipo.int/pct/en/)')
    st.markdown('- [WIPO – PCT Applicant’s Guide](https://www.wipo.int/pct/en/guide/)')
    st.markdown('- [WIPO PATENTSCOPE](https://patentscope.wipo.int/)')

elif page=='My Ideas':
    st.markdown('<div class="hero"><div class="hero-kicker">Your workspace</div><h1>My saved inventions</h1><p>Keep your ideas and return to them when you are ready to compare or improve them.</p></div>',unsafe_allow_html=True)
    ideas=list_ideas()
    if not ideas: st.info('No saved inventions yet. Run a discovery search and save your idea.')
    for idea in ideas:
        with st.container(border=True):
            st.markdown(f'**{html.escape(idea["name"])}** · {idea["created"]}')
            st.write(idea['description'])
            x,y=st.columns([4,1])
            with x:
                if st.button('Load into discovery',key=f'load_{idea["id"]}'): st.session_state.idea_name=idea['name']; st.session_state.description=idea['description']; go('Discover')
            with y:
                if st.button('Delete',key=f'del_{idea["id"]}'): delete_idea(idea['id']); st.rerun()

st.markdown('''<div class="footer">InventSafe is an early-stage research and awareness tool. Search results depend on the local records supplied or uploaded. Text similarity, feature overlap, and risk bands are not legal opinions, patentability probabilities, or guarantees. Review full patent claims and consult a registered patent professional before filing or making commercial decisions.</div>''',unsafe_allow_html=True)
