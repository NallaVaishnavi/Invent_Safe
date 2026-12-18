from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from xml.sax.saxutils import escape
from analysis import compare_features, improvement_suggestions

def build_report(idea, description, matches, assessment):
    b=BytesIO()
    doc=SimpleDocTemplate(b,pagesize=A4,rightMargin=17*mm,leftMargin=17*mm,topMargin=16*mm,bottomMargin=16*mm)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='SmallGrey',parent=styles['BodyText'],fontSize=8,textColor=colors.HexColor('#64748b'),leading=11))
    styles.add(ParagraphStyle(name='SectionBlue',parent=styles['Heading2'],textColor=colors.HexColor('#244b91'),spaceBefore=12,spaceAfter=6))
    story=[Paragraph('InventSafe – Invention Discovery & Comparison Report',styles['Title']),
           Paragraph('Preliminary research summary · Not a legal opinion',styles['SmallGrey']),Spacer(1,8),
           Paragraph('<b>Invention:</b> '+escape(idea or 'Untitled invention'),styles['BodyText']),Spacer(1,5),
           Paragraph('<b>Description</b>',styles['Heading3']),Paragraph(escape(description or ''),styles['BodyText']),Spacer(1,9),
           Paragraph('Search overview',styles['SectionBlue'])]
    overview=[["Related records",str(len(matches))],["Highest text similarity",f"{assessment.get('similarity',0):.1f}%"],["Preliminary risk band",f"{assessment.get('level','Not assessed')} ({assessment.get('risk_percent',0):.1f}%)"],["Text difference indicator",f"{100-assessment.get('similarity',0):.1f}%"]]
    t=Table(overview,colWidths=[65*mm,95*mm]); t.setStyle(TableStyle([('BACKGROUND',(0,0),(0,-1),colors.HexColor('#eef3fb')),('TEXTCOLOR',(0,0),(-1,-1),colors.HexColor('#1e3353')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#dce4f0')),('FONTNAME',(0,0),(-1,-1),'Helvetica'),('FONTSIZE',(0,0),(-1,-1),9),('PADDING',(0,0),(-1,-1),7)])); story += [t,Spacer(1,6),Paragraph(escape(assessment.get('reason','')),styles['SmallGrey'])]
    if not matches:
        story += [Spacer(1,8),Paragraph('No matching records found in the currently loaded dataset. This does not prove that no similar patent exists elsewhere.',styles['BodyText'])]
    for i,r in enumerate(matches,1):
        cmp=compare_features(description,r)
        title=r.get('title') or 'Patent title not available in supplied dataset'
        parts=[Paragraph(f'{i}. {escape(title)}',styles['Heading3']),
               Paragraph(f"<b>Publication:</b> {escape(r.get('publication_number','Not listed'))} &nbsp; | &nbsp; <b>Applicant:</b> {escape(r.get('applicant','Not listed'))}",styles['BodyText']),
               Paragraph(f"<b>Country:</b> {escape(r.get('country_label','Not specified'))} &nbsp; | &nbsp; <b>Similarity:</b> {float(r.get('similarity',0)):.1f}%",styles['BodyText'])]
        if r.get('technology'): parts.append(Paragraph('<b>Technology:</b> '+escape(r['technology']),styles['BodyText']))
        if r.get('abstract') or r.get('problem') or r.get('solution'):
            parts.append(Paragraph('<b>Technical summary:</b> '+escape(' '.join(x for x in [r.get('abstract',''),r.get('problem',''),r.get('solution','')] if x)),styles['BodyText']))
        parts.append(Paragraph('<b>Shared concepts:</b> '+escape(', '.join(cmp['shared_terms']) or 'No clear shared terms identified'),styles['BodyText']))
        parts.append(Paragraph('<b>Invention-description terms not identified in this record:</b> '+escape(', '.join(cmp['user_only_terms']) or 'None identified'),styles['BodyText']))
        parts.append(Paragraph('<b>Record terms not identified in your description:</b> '+escape(', '.join(cmp['patent_only_terms']) or 'None identified'),styles['BodyText']))
        if r.get('source'): parts.append(Paragraph('<link href="'+escape(r['source'])+'" color="#2457b7">Open original source record</link>',styles['SmallGrey']))
        story += [KeepTogether(parts),Spacer(1,10)]
    story += [Paragraph('Improvement questions to investigate',styles['SectionBlue'])]
    for x in improvement_suggestions(description,matches): story.append(Paragraph('• '+escape(x),styles['BodyText']))
    story += [Spacer(1,10),Paragraph('Important limitations',styles['SectionBlue']),Paragraph('InventSafe compares text in the records currently loaded. Some supplied records may have incomplete titles, abstracts, or technical details. Similarity and difference indicators are text-based screening aids, not proof of novelty, inventive step, infringement, freedom to operate, or probability of patent grant. A missing match does not establish that an invention is new. Review full patent claims and consult a registered patent professional.',styles['SmallGrey'])]
    doc.build(story)
    return b.getvalue()
