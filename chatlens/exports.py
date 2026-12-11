"""Professional, local evidence reports with Word and PDF formats."""
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def _strings(lang):
    pt=lang=="pt"
    return {"title":"Relatório de evidências" if pt else "Evidence report","generated":"Gerado (UTC)" if pt else "Generated (UTC)",
            "question":"Pergunta / âmbito" if pt else "Question / scope","answer":"Resposta local" if pt else "Local answer",
            "evidence":"Mensagens citadas" if pt else "Cited messages","source":"Fonte" if pt else "Source",
            "notice":"O relatório contém apenas os registos importados e as mensagens apresentadas. Não comprova a completude nem a autenticidade externa da conversa." if pt else "The report contains only imported records and the displayed messages. It does not establish completeness or external authenticity.",
            "utc":"Hora UTC" if pt else "UTC time","raw":"Hora original" if pt else "Original time","page":"Página" if pt else "Page"}

def _meta(row,s):
    return f"{row.get('platform','')} · {row.get('chat','')}\n{s['raw']}: {row.get('raw_time','')} · {s['utc']}: {row.get('time_utc','')}\n{s['source']}: {row.get('source','')} · {row.get('locator','')}\nSHA-256: {row.get('source_digest','')}"

def write_docx(path,report,language="pt"):
    s=_strings(language); path=Path(path); d=Document();sec=d.sections[0]
    sec.top_margin=Inches(.75);sec.bottom_margin=Inches(.75);sec.left_margin=Inches(.85);sec.right_margin=Inches(.85)
    styles=d.styles; styles["Normal"].font.name="Aptos";styles["Normal"].font.size=Pt(10.5)
    for key,size in [("Title",28),("Heading 1",17),("Heading 2",13)]:
        styles[key].font.name="Aptos";styles[key].font.size=Pt(size);styles[key].font.color.rgb=RGBColor.from_string("4256C5")
    h=sec.header.paragraphs[0];h.text="CHATLENS  /  CONVERSATION INTELLIGENCE";h.runs[0].font.color.rgb=RGBColor.from_string("4256C5");h.runs[0].font.bold=True
    foot=sec.footer.paragraphs[0];foot.text="ChatLens  ·  Local evidence archive";foot.alignment=WD_ALIGN_PARAGRAPH.CENTER
    d.add_heading(s["title"],0);d.add_paragraph(s["generated"]+": "+datetime.now(timezone.utc).isoformat(timespec="seconds"))
    d.add_heading(s["question"],1);d.add_paragraph(report.get("question","") or "—")
    d.add_heading(s["answer"],1);d.add_paragraph(report.get("answer","") or "—")
    d.add_paragraph(report.get("notice",""));d.add_paragraph(s["notice"])
    evidence=report.get("evidence",[])[:100];d.add_heading(f"{s['evidence']} · {len(evidence)}",1)
    for i,row in enumerate(evidence,1):
        d.add_heading(f"{i:02d}  ·  {row.get('sender','')}",2)
        p=d.add_paragraph(_meta(row,s));p.runs[0].font.size=Pt(9);p.runs[0].font.color.rgb=RGBColor.from_string("647084")
        d.add_paragraph(row.get("body",""))
    d.save(path);return path

def _pdf_font():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    candidates=[("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
                ("C:/Windows/Fonts/arial.ttf","C:/Windows/Fonts/arialbd.ttf"),
                ("/System/Library/Fonts/Supplemental/Arial.ttf","/System/Library/Fonts/Supplemental/Arial Bold.ttf")]
    for regular,bold in candidates:
        if Path(regular).is_file() and Path(bold).is_file():
            pdfmetrics.registerFont(TTFont("ChatLens",regular));pdfmetrics.registerFont(TTFont("ChatLens-Bold",bold))
            return "ChatLens","ChatLens-Bold"
    return "Helvetica","Helvetica-Bold"

def write_pdf(path,report,language="pt"):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
    s=_strings(language);path=Path(path);font,bold=_pdf_font()
    accent=colors.HexColor("#4256C5");muted=colors.HexColor("#647084");ink=colors.HexColor("#17243A")
    def style(name,size,leading,col=ink,fn=font):return ParagraphStyle(name,fontName=fn,fontSize=size,leading=leading,textColor=col,alignment=TA_LEFT,spaceAfter=7,splitLongWords=1)
    title=style("title",26,31,accent,bold);head=style("heading",14,19,accent,bold);body=style("body",10,15);small=style("small",8,12,muted)
    def p(text,sty):
        value=escape(str(text or "—")).replace("\n","<br/>")
        if font=="Helvetica":value=value.encode("cp1252","replace").decode("cp1252")
        return Paragraph(value,sty)
    def page(canvas,doc):
        width,height=A4;canvas.setFont(bold,10);canvas.setFillColor(accent);canvas.drawString(46,height-28,"CHATLENS / CONVERSATION INTELLIGENCE")
        canvas.setStrokeColor(colors.HexColor("#DCE3F1"));canvas.line(46,height-36,width-46,height-36)
        canvas.setFont(font,8);canvas.setFillColor(muted);canvas.drawString(46,24,"ChatLens  ·  Local evidence archive");canvas.drawRightString(width-46,24,f"{s['page']} {doc.page}")
    story=[p(s["title"],title),p(s["generated"]+": "+datetime.now(timezone.utc).isoformat(timespec="seconds"),small),
           p(s["question"],head),p(report.get("question",""),body),p(s["answer"],head),p(report.get("answer",""),body),
           p(report.get("notice",""),small),p(s["notice"],small)]
    if font=="Helvetica":story.append(p("PDF font fallback: unsupported glyphs may be replaced; Word retains Unicode text.",small))
    evidence=report.get("evidence",[])[:100];story.append(p(f"{s['evidence']} · {len(evidence)}",head))
    for i,row in enumerate(evidence,1):
        story.extend([Spacer(1,7),p(f"{i:02d}  ·  {row.get('sender','')}",head),p(_meta(row,s),small),p(row.get("body",""),body)])
    SimpleDocTemplate(str(path),pagesize=A4,leftMargin=46,rightMargin=46,topMargin=51,bottomMargin=43,title="ChatLens evidence report").build(story,onFirstPage=page,onLaterPages=page)
    return path
