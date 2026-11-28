"""Export the technical report as a portable, printable PDF."""
import json

from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

import config


def report() -> None:
    output = config.OUTPUTS
    audit = json.loads((output / "cache_demo.json").read_text(encoding="utf-8"))
    pages = [
        ("The film", [
            ("Story and audience", "Sara helps an elderly neighbour by carrying her water can home. The sapling she receives in return grows into shade for the whole village. The film is for Ethiopian families and children, especially viewers watching on phones. Amharic carries the story and English subtitles make it easier to share across languages."),
            ("Creative decisions", "The story preserves Sara's mother, the elder's dialogue and the final proverb about kindness. The gold dress, teal schoolbag and two braids keep Sara recognisable. The watering scene and the wide canopy shot make the relationship between daily care and shared shade visible."),
            ("Audience learning", "Both three-viewer rounds are still pending. The radio cut and near-final cut are available for review. The first round should test comprehension and pacing. The second should test pronunciation, subtitles on phones and the clarity of the final image. Record actual observations and resulting changes in DESIGN.md."),
            ("Delivery", "The two 75.96-second films use 24 fps H.264 video with stereo AAC. Both measure -14.0 LUFS integrated and about -0.9 dBFS true peak. The story uses fictional illustrated characters and a stock synthetic voice. A bilingual end card discloses AI use."),
        ]),
        ("The pipeline", [
            ("Hardest problem", "Gemini returned HTTP 429 at three narration requests per minute. Immediate retries exhausted the retry budget. A bounded backoff gave the quota time to recover, and per-line WAV caching preserved six completed takes across the restart. The finished cut contains ten narration takes."),
            ("A suggested practice that helped", "Timing from speech improved the edit. The first take lasted 6.16 seconds, so a planned six-second shot became 6.61 seconds to include a pause. Measuring speech duration before rendering gives dialogue room and reduces repeated edits."),
            ("A practice that needed adjustment", "A generic short retry loop worked poorly against a rate window. The repeated 429 responses show why retry policy needs to reflect the service. The build now pauses after rate-limit responses and reuses earlier successes."),
            ("Beyond the basic cut", f"The cache audit deliberately edits a line in an isolated storyboard. It regenerated {audit['rewritten'][0]} in {audit['seconds']:.2f} seconds and reused nine takes. It checks file timestamps and writes a machine-readable result. This makes the walkthrough claim verifiable."),
            ("Next production step", "Review the radio and picture cuts with intended viewers and record concrete changes. A next iteration could add a timed pronunciation review and use the edited dialogue as a baseline for comparing Afaan Oromo or Tigrinya only if a speaker is available to verify it."),
        ]),
    ]
    ink = colors.HexColor("#263c34")
    gold = colors.HexColor("#896226")
    heading = ParagraphStyle("Heading", fontName="Helvetica-Bold", fontSize=14, leading=17,
                             spaceBefore=12, spaceAfter=5, textColor=ink)
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=11,
                          leading=16, alignment=TA_LEFT, textColor=colors.HexColor("#332a24"))
    title_style = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=34,
                                 leading=41, textColor=ink, spaceAfter=18)
    label = ParagraphStyle("Label", fontName="Helvetica-Bold", fontSize=10, leading=14,
                          textColor=gold)
    flow = []
    for index, (title, sections) in enumerate(pages):
        if index:
            flow.append(PageBreak())
        flow.extend([Paragraph("A DROP OF HOPE / TECHNICAL REPORT", label), Spacer(1, 9),
                     Paragraph(escape(title), title_style)])
        for subtitle, paragraph in sections:
            flow.extend([Paragraph(escape(subtitle), heading), Paragraph(escape(paragraph), body)])

    def footer(canvas, doc):
        canvas.setStrokeColor(gold)
        canvas.line(48, 49, A4[0] - 48, 49)
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(ink)
        canvas.drawString(48, 34, "Heritage Short")
        canvas.drawRightString(A4[0] - 48, 34, str(doc.page))

    document = SimpleDocTemplate(str(output / "report.pdf"), pagesize=A4,
                                 leftMargin=48, rightMargin=48, topMargin=46, bottomMargin=68,
                                 title="A Drop of Hope - Technical Report")
    document.build(flow, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    report()
