"""Text-selectable resume PDFs, with user-provided markup escaped."""
import io
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether
from reportlab.lib.enums import TA_LEFT, TA_CENTER

def _plain(value):
    return str(value or "")

def _safe(value):
    return escape(_plain(value)).replace("\n","<br/>")

def _join(*values, sep=" | "):
    return sep.join(_plain(v) for v in values if v)

def _items(value):
    if isinstance(value,list):
        return value
    return [value] if value else []

def generate_resume_pdf(resume_data:dict,template:str="modern")->bytes:
    theme={"modern":("#3C3080",TA_CENTER,24),"ats_friendly":("#161616",TA_LEFT,21),"minimal":("#2D5362",TA_LEFT,22)}
    accent,align,size=theme.get(template,theme["modern"])
    styles={
        "name":ParagraphStyle("name",fontName="Helvetica-Bold",fontSize=size,leading=size+5,textColor=colors.HexColor(accent),alignment=align,spaceAfter=5),
        "contact":ParagraphStyle("contact",fontName="Helvetica",fontSize=9,leading=13,alignment=align,spaceAfter=6),
        "heading":ParagraphStyle("heading",fontName="Helvetica-Bold",fontSize=11,leading=15,textColor=colors.HexColor(accent),spaceBefore=11,spaceAfter=4,keepWithNext=True),
        "item":ParagraphStyle("item",fontName="Helvetica-Bold",fontSize=10,leading=14,spaceAfter=3,keepWithNext=True),
        "body":ParagraphStyle("body",fontName="Helvetica",fontSize=10,leading=14,spaceAfter=4),
    }
    story=[]
    def add(text,style="body"):
        if text:story.append(Paragraph(_safe(text),styles[style]))
    def section(title,rows):
        rows=[(a,b) for a,b in rows if a or b]
        if not rows:return
        add(title.upper(),"heading")
        for a,b in rows:
            add(a,"item" if b else "body")
            add(b)
    personal=resume_data.get("personal_details") or {}
    add(personal.get("name") or "Resume","name")
    add(_join(*(personal.get(k) for k in ("email","phone","location","linkedin","github","website","portfolio"))),"contact")
    section("Summary",[("",resume_data.get("summary") or resume_data.get("ai_summary"))])
    skills=[]
    for v in resume_data.get("skills") or []:
        if isinstance(v,dict):skills.extend(str(x) for x in v.get("skills",[]))
        else:skills.append(str(v))
    section("Skills",[("",", ".join(skills))])
    section("Experience",[(_join(x.get("position"),x.get("company"),sep=" — "),_join(_join(x.get("start_date"),x.get("end_date"),sep=" – "),"\n".join("• "+str(a) for a in _items(x.get("description"))),sep="\n")) for x in resume_data.get("experience") or [] if isinstance(x,dict)])
    section("Education",[(_join(x.get("degree"),x.get("field"),sep=" — "),_join(x.get("institution"),x.get("start_date"),x.get("end_date"),x.get("gpa"))) for x in resume_data.get("education") or [] if isinstance(x,dict)])
    section("Projects",[(x.get("name"),_join(x.get("description"),", ".join(map(str,_items(x.get("technologies")))),"\n".join(map(str,_items(x.get("highlights")))),x.get("github_url"),x.get("live_url"),sep="\n")) for x in resume_data.get("projects") or [] if isinstance(x,dict)])
    section("Credentials",[(x.get("name"),_join(x.get("issuer"),x.get("date"),x.get("url"))) for x in resume_data.get("certifications") or [] if isinstance(x,dict)])
    section("Achievements",[(x.get("title"),x.get("description")) for x in resume_data.get("achievements") or [] if isinstance(x,dict)])
    section("Languages",[(x.get("name"),x.get("proficiency")) for x in resume_data.get("languages") or [] if isinstance(x,dict)])
    output=io.BytesIO()
    SimpleDocTemplate(output,pagesize=A4,rightMargin=42,leftMargin=42,topMargin=38,bottomMargin=38,title="Resume").build(story)
    return output.getvalue()
