from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas


OUTPUT = r"G:\thesis\GoogleCloudPlatformSOAR\rp\sequence diagram\deployment-topology.pdf"
PAGE_WIDTH = 520
PAGE_HEIGHT = 720


def wrapped_lines(text, font_name, font_size, max_width):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if stringWidth(candidate, font_name, font_size) <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def draw_box(pdf, x, y, width, height, text, fill, stroke="#456A8B"):
    pdf.setStrokeColor(HexColor(stroke))
    pdf.setFillColor(HexColor(fill))
    pdf.setLineWidth(1)
    pdf.roundRect(x, y, width, height, 5, stroke=1, fill=1)

    font_name = "Helvetica"
    font_size = 10.5
    lines = wrapped_lines(text, font_name, font_size, width - 14)
    line_height = 11
    start_y = y + (height + (len(lines) - 1) * line_height) / 2 - 4
    pdf.setFillColor(HexColor("#1F2933"))
    pdf.setFont(font_name, font_size)
    for index, line in enumerate(lines):
        text_width = stringWidth(line, font_name, font_size)
        pdf.drawString(x + (width - text_width) / 2, start_y - index * line_height, line)


def arrow(pdf, x1, y1, x2, y2, dashed=False):
    pdf.setStrokeColor(HexColor("#3E5264"))
    pdf.setFillColor(HexColor("#3E5264"))
    pdf.setLineWidth(1)
    pdf.setDash(4, 3) if dashed else pdf.setDash()
    pdf.line(x1, y1, x2, y2)

    if abs(x2 - x1) >= abs(y2 - y1):
        direction = 1 if x2 >= x1 else -1
        points = [(x2, y2), (x2 - 7 * direction, y2 + 3.5), (x2 - 7 * direction, y2 - 3.5)]
    else:
        direction = 1 if y2 >= y1 else -1
        points = [(x2, y2), (x2 + 3.5, y2 - 7 * direction), (x2 - 3.5, y2 - 7 * direction)]
    path = pdf.beginPath()
    path.moveTo(*points[0])
    path.lineTo(*points[1])
    path.lineTo(*points[2])
    path.close()
    pdf.drawPath(path, stroke=0, fill=1)
    pdf.setDash()


def poly_arrow(pdf, points, dashed=False):
    pdf.setStrokeColor(HexColor("#3E5264"))
    pdf.setFillColor(HexColor("#3E5264"))
    pdf.setLineWidth(1)
    pdf.setDash(4, 3) if dashed else pdf.setDash()
    path = pdf.beginPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    pdf.drawPath(path, stroke=1, fill=0)

    x1, y1 = points[-2]
    x2, y2 = points[-1]
    if abs(x2 - x1) >= abs(y2 - y1):
        direction = 1 if x2 >= x1 else -1
        arrow_points = [(x2, y2), (x2 - 7 * direction, y2 + 3.5), (x2 - 7 * direction, y2 - 3.5)]
    else:
        direction = 1 if y2 >= y1 else -1
        arrow_points = [(x2, y2), (x2 + 3.5, y2 - 7 * direction), (x2 - 3.5, y2 - 7 * direction)]
    head = pdf.beginPath()
    head.moveTo(*arrow_points[0])
    head.lineTo(*arrow_points[1])
    head.lineTo(*arrow_points[2])
    head.close()
    pdf.drawPath(head, stroke=0, fill=1)
    pdf.setDash()


pdf = canvas.Canvas(OUTPUT, pagesize=(PAGE_WIDTH, PAGE_HEIGHT))
pdf.setTitle("Deployment topology of the serverless SOAR platform")

pdf.setStrokeColor(HexColor("#356A91"))
pdf.setLineWidth(1.2)
pdf.setDash(6, 4)
pdf.roundRect(18, 90, 484, 608, 8, stroke=1, fill=0)
pdf.setDash()
pdf.setFillColor(HexColor("#234E70"))
pdf.setFont("Helvetica-Bold", 11)
pdf.drawString(30, 705, "Google Cloud deployment boundary")

draw_box(pdf, 150, 642, 220, 42, "Protected resources: GCE, IAM, GKE, Storage, SQL", "#EAF3FA")
draw_box(pdf, 150, 580, 220, 42, "Detection sensors: SCC and Cloud Audit Logs", "#EAF3FA")
arrow(pdf, 260, 642, 260, 622)

draw_box(pdf, 150, 518, 220, 42, "Eventarc triggers", "#EAF3FA")
draw_box(pdf, 150, 456, 220, 42, "Pub/Sub topics and subscriptions", "#FFF2D9")
draw_box(pdf, 390, 456, 92, 42, "Dead letter topic", "#FFF2D9")
arrow(pdf, 260, 580, 260, 560)
arrow(pdf, 260, 518, 260, 498)
arrow(pdf, 370, 477, 390, 477, dashed=True)
pdf.setFillColor(HexColor("#566573"))
pdf.setFont("Helvetica", 8)
pdf.drawString(393, 503, "failed delivery")

draw_box(pdf, 150, 394, 220, 42, "Cloud Run message processor", "#EAF3FA")
draw_box(pdf, 150, 332, 220, 42, "Cloud Workflows orchestration", "#EAF3FA")
arrow(pdf, 260, 456, 260, 436)
arrow(pdf, 260, 394, 260, 374)

draw_box(pdf, 30, 252, 200, 44, "Cloud Functions\nlightweight responders", "#EAF3FA")
draw_box(pdf, 290, 252, 200, 44, "Cloud Run\nisolation and forensics", "#EAF3FA")
poly_arrow(pdf, [(260, 332), (260, 316), (130, 316), (130, 296)])
poly_arrow(pdf, [(260, 332), (260, 316), (390, 316), (390, 296)])

draw_box(pdf, 160, 184, 200, 42, "Google Cloud APIs\ncontainment actions", "#EAF3FA")
arrow(pdf, 180, 252, 205, 226)
arrow(pdf, 340, 252, 315, 226)

draw_box(pdf, 30, 112, 200, 44, "Cloud Logging and Monitoring", "#EAF3FA")
draw_box(pdf, 290, 112, 200, 44, "Forensic evidence bucket", "#FFF2D9")
arrow(pdf, 130, 252, 130, 156)
arrow(pdf, 390, 252, 390, 156)

draw_box(pdf, 160, 24, 200, 44, "External SOC tools\nSlack and Jira", "#EAF7ED", stroke="#4F7A5B")
arrow(pdf, 130, 112, 215, 68)
arrow(pdf, 390, 112, 305, 68)

pdf.setFillColor(HexColor("#566573"))
pdf.setFont("Helvetica", 8)
pdf.drawCentredString(PAGE_WIDTH / 2, 4, "Events move downward from detection to containment, evidence storage, and SOC reporting.")

pdf.showPage()
pdf.save()
