from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas


OUTPUT_DIR = Path(r"G:\thesis\GoogleCloudPlatformSOAR\rp\sequence diagram")
PAGE_WIDTH = 600
PAGE_HEIGHT = 440
TOP_BOX_Y = 386
TOP_BOX_HEIGHT = 42
LIFELINE_BOTTOM = 14


def wrap_text(text, font_name, font_size, max_width):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        line = ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if stringWidth(candidate, font_name, font_size) <= max_width:
                line = candidate
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def draw_centered_lines(pdf, lines, center_x, center_y, font_name, font_size, leading):
    pdf.setFont(font_name, font_size)
    start_y = center_y + ((len(lines) - 1) * leading) / 2 - font_size * 0.32
    for index, line in enumerate(lines):
        width = stringWidth(line, font_name, font_size)
        pdf.drawString(center_x - width / 2, start_y - index * leading, line)


def draw_participant(pdf, center_x, label, box_width):
    x = center_x - box_width / 2
    pdf.setStrokeColor(HexColor("#465A6E"))
    pdf.setFillColor(HexColor("#EAF3FA"))
    pdf.setLineWidth(1)
    pdf.roundRect(x, TOP_BOX_Y, box_width, TOP_BOX_HEIGHT, 4, stroke=1, fill=1)
    pdf.setFillColor(HexColor("#172B3A"))
    lines = wrap_text(label, "Helvetica-Bold", 6.8, box_width - 8)
    draw_centered_lines(pdf, lines, center_x, TOP_BOX_Y + TOP_BOX_HEIGHT / 2, "Helvetica-Bold", 6.8, 7.6)
    pdf.setStrokeColor(HexColor("#7A8791"))
    pdf.setLineWidth(0.7)
    pdf.setDash(3, 3)
    pdf.line(center_x, TOP_BOX_Y, center_x, LIFELINE_BOTTOM)
    pdf.setDash()


def draw_arrow_head(pdf, x1, y1, x2, y2):
    pdf.setFillColor(HexColor("#23394D"))
    if x2 >= x1:
        points = [(x2, y2), (x2 - 7, y2 + 3.4), (x2 - 7, y2 - 3.4)]
    else:
        points = [(x2, y2), (x2 + 7, y2 + 3.4), (x2 + 7, y2 - 3.4)]
    path = pdf.beginPath()
    path.moveTo(*points[0])
    path.lineTo(*points[1])
    path.lineTo(*points[2])
    path.close()
    pdf.drawPath(path, stroke=0, fill=1)


def draw_message(pdf, source_x, target_x, y, label, dashed=False):
    pdf.setStrokeColor(HexColor("#23394D"))
    pdf.setLineWidth(0.9)
    pdf.setDash(4, 3) if dashed else pdf.setDash()
    pdf.line(source_x, y, target_x, y)
    pdf.setDash()
    draw_arrow_head(pdf, source_x, y, target_x, y)

    max_width = max(62, abs(target_x - source_x) - 10)
    lines = wrap_text(label, "Helvetica", 6.6, max_width)
    leading = 7.6
    label_width = min(max(stringWidth(line, "Helvetica", 6.6) for line in lines) + 8, max_width + 8)
    label_height = len(lines) * leading + 3
    center_x = (source_x + target_x) / 2
    center_y = y + 8 + (len(lines) - 1) * leading / 2
    pdf.setFillColor(white)
    pdf.rect(center_x - label_width / 2, center_y - label_height / 2, label_width, label_height, stroke=0, fill=1)
    pdf.setFillColor(HexColor("#172B3A"))
    draw_centered_lines(pdf, lines, center_x, center_y, "Helvetica", 6.6, leading)


def draw_note(pdf, center_x, y, text):
    width = 210
    height = 30
    x = min(max(center_x - width / 2, 10), PAGE_WIDTH - width - 10)
    pdf.setStrokeColor(HexColor("#5D6770"))
    pdf.setFillColor(HexColor("#F3F5F7"))
    pdf.setLineWidth(0.9)
    pdf.roundRect(x, y - height / 2, width, height, 4, stroke=1, fill=1)
    pdf.setFillColor(HexColor("#172B3A"))
    lines = wrap_text(text, "Helvetica-Bold", 6.8, width - 14)
    draw_centered_lines(pdf, lines, x + width / 2, y, "Helvetica-Bold", 6.8, 7.8)


def generate(filename, participants, steps):
    output = OUTPUT_DIR / filename
    pdf = canvas.Canvas(str(output), pagesize=(PAGE_WIDTH, PAGE_HEIGHT))
    pdf.setTitle(filename.removesuffix(".pdf").replace("-", " "))

    left = 36
    right = PAGE_WIDTH - 36
    spacing = (right - left) / (len(participants) - 1)
    positions = {name: left + index * spacing for index, (name, _) in enumerate(participants)}
    box_width = min(68, spacing - 5)

    for name, label in participants:
        draw_participant(pdf, positions[name], label, box_width)

    y = 358
    for step in steps:
        if step[0] == "note":
            _, actor, text = step
            draw_note(pdf, positions[actor], y - 2, text)
            y -= 32
            continue

        kind, source, target, label = step
        draw_message(pdf, positions[source], positions[target], y, label, dashed=(kind == "response"))
        y -= 22

    pdf.setStrokeColor(HexColor("#7A8791"))
    pdf.setLineWidth(0.6)
    pdf.line(18, 10, PAGE_WIDTH - 18, 10)
    pdf.showPage()
    pdf.save()


COMMON_START = [
    ("message", "source", "eventarc", "Publish event"),
    ("message", "eventarc", "pubsub", "Route to queue"),
    ("message", "pubsub", "workflow", "Trigger workflow"),
]


generate(
    "gce-sequence-portrait.pdf",
    [("source", "SCC"), ("eventarc", "Eventarc"), ("pubsub", "Pub/Sub"), ("workflow", "Cloud Workflows"),
     ("intel", "Threat Intel"), ("api", "Compute API"), ("forensics", "Cloud Run Forensics"), ("soc", "SOC")],
    COMMON_START + [
        ("note", "workflow", "Normalize, correlate, enrich, and calculate the risk score"),
        ("message", "workflow", "intel", "Enrich suspicious indicators"),
        ("response", "intel", "workflow", "Return reputation context"),
        ("message", "workflow", "api", "Apply isolation network tag"),
        ("response", "api", "workflow", "Return isolation status"),
        ("message", "workflow", "api", "Block project-level SSH keys"),
        ("message", "workflow", "api", "Create forensic disk snapshot"),
        ("response", "api", "workflow", "Return snapshot operation ID"),
        ("message", "workflow", "api", "Stop compromised instance"),
        ("message", "workflow", "forensics", "Send snapshot metadata"),
        ("response", "forensics", "workflow", "Return forensic evidence reference"),
        ("message", "workflow", "soc", "Send Slack and Jira incident report"),
    ],
)


generate(
    "sa-compromise-sequence-portrait.pdf",
    [("source", "Cloud Audit Logs"), ("eventarc", "Eventarc"), ("pubsub", "Pub/Sub"), ("workflow", "Cloud Workflows"),
     ("intel", "Threat Intel"), ("api", "IAM and Resource Manager APIs"),
     ("evidence", "Cloud Logging / Audit Evidence"), ("soc", "SOC")],
    COMMON_START + [
        ("note", "workflow", "Normalize event, validate IAM action, enrich, and score"),
        ("message", "workflow", "intel", "Enrich suspicious caller IP"),
        ("response", "intel", "workflow", "Return reputation context"),
        ("message", "workflow", "api", "Disable user-managed service account keys"),
        ("response", "api", "workflow", "Return key disable status"),
        ("message", "workflow", "api", "Remove critical project-level IAM role bindings"),
        ("response", "api", "workflow", "Return IAM policy update status"),
        ("message", "workflow", "evidence", "Store audit event, risk score, actions, and timeline"),
        ("response", "evidence", "workflow", "Return audit evidence reference"),
        ("message", "workflow", "soc", "Send Slack and Jira report with IAM evidence"),
    ],
)


generate(
    "gke-pod-compromise-sequence-portrait.pdf",
    [("source", "Security Command Center"), ("eventarc", "Eventarc"), ("pubsub", "Pub/Sub"), ("workflow", "Cloud Workflows"),
     ("intel", "Threat Intel"), ("api", "Kubernetes API"), ("forensics", "Cloud Run Forensics"), ("soc", "SOC")],
    COMMON_START + [
        ("note", "workflow", "Normalize, correlate, enrich, and calculate the risk score"),
        ("message", "workflow", "intel", "Enrich indicator if available"),
        ("response", "intel", "workflow", "Return enrichment result"),
        ("message", "workflow", "api", "Get cluster, namespace, and pod"),
        ("message", "workflow", "api", "Apply quarantine label to affected pod"),
        ("response", "api", "workflow", "Return pod isolation status"),
        ("message", "workflow", "api", "Evict affected pod when required"),
        ("response", "api", "workflow", "Return pod eviction status"),
        ("message", "workflow", "forensics", "Store pod metadata, image, labels, and runtime context"),
        ("response", "forensics", "workflow", "Return forensic evidence reference"),
        ("message", "workflow", "soc", "Send Slack and Jira incident report"),
    ],
)


generate(
    "storage-exfil-sequence-portrait.pdf",
    [("source", "Cloud Audit Logs"), ("eventarc", "Eventarc"), ("pubsub", "Pub/Sub"), ("workflow", "Cloud Workflows"),
     ("intel", "Threat Intel"), ("api", "Cloud Storage API"), ("forensics", "Cloud Run Forensics"), ("soc", "SOC")],
    COMMON_START + [
        ("note", "workflow", "Normalize event, check access thresholds, enrich, and score"),
        ("message", "workflow", "intel", "Enrich source IP reputation"),
        ("response", "intel", "workflow", "Return reputation context"),
        ("message", "workflow", "api", "Remove risky bucket IAM permissions"),
        ("response", "api", "workflow", "Return IAM update status"),
        ("message", "workflow", "api", "Enable uniform bucket-level access"),
        ("message", "workflow", "api", "Enable object versioning and retention"),
        ("response", "api", "workflow", "Return bucket protection status"),
        ("message", "workflow", "forensics", "Export bucket metadata, principal, access pattern, and audit references"),
        ("response", "forensics", "workflow", "Return evidence object path"),
        ("message", "workflow", "soc", "Send urgent Slack and Jira notification"),
    ],
)


generate(
    "cloudsql-abuse-sequence-portrait.pdf",
    [("source", "Audit Logs / SCC"), ("eventarc", "Eventarc"), ("pubsub", "Pub/Sub"), ("workflow", "Cloud Workflows"),
     ("intel", "Threat Intel"), ("api", "Cloud SQL Admin API"), ("forensics", "Cloud Run Forensics"), ("soc", "SOC")],
    COMMON_START + [
        ("note", "workflow", "Normalize, correlate, enrich, and calculate the risk score"),
        ("message", "workflow", "intel", "Enrich source indicator if available"),
        ("response", "intel", "workflow", "Return reputation context"),
        ("message", "workflow", "api", "Disable public or external database access"),
        ("response", "api", "workflow", "Return network protection status"),
        ("message", "workflow", "api", "Reset or rotate exposed database credentials"),
        ("response", "api", "workflow", "Return credential update status"),
        ("message", "workflow", "api", "Create on-demand forensic backup"),
        ("response", "api", "workflow", "Return backup operation ID"),
        ("message", "workflow", "forensics", "Store audit logs and backup reference"),
        ("response", "forensics", "workflow", "Return evidence object path"),
        ("message", "workflow", "soc", "Send Slack and Jira incident report"),
    ],
)
