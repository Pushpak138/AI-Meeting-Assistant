from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from xml.sax.saxutils import escape


def generate_pdf(summary, transcript, output_path):

    doc = SimpleDocTemplate(output_path, pagesize=A4)

    styles = getSampleStyleSheet()
    content = []

    content.append(Paragraph("AI Meeting Report", styles["Title"]))
    content.append(Spacer(1, 0.3 * inch))

    content.append(Paragraph("Meeting Summary", styles["Heading1"]))
    content.append(Paragraph(
        escape(summary).replace("\n", "<br/>"),
        styles["BodyText"]
    ))

    content.append(Spacer(1, 0.3 * inch))

    content.append(Paragraph("Meeting Transcript", styles["Heading1"]))
    content.append(Paragraph(
        escape(transcript),
        styles["BodyText"]
    ))

    doc.build(content)