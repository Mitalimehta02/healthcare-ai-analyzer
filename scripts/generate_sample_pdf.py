"""Generate a sample clinical PDF with lab result tables for demo purposes."""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


def build_sample_pdf(path: str) -> None:
    doc = SimpleDocTemplate(path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Clinical Laboratory Report", styles["Title"]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Patient: Maria Gomez &nbsp;&nbsp; MRN: HX-449201 &nbsp;&nbsp; DOB: 04/18/1978", styles["Normal"]))
    story.append(Paragraph("Phone: 415-555-0198 &nbsp;&nbsp; Ordering Physician: Dr. Sarah Chen", styles["Normal"]))
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("Clinical Summary", styles["Heading2"]))
    story.append(Paragraph(
        "The patient has type 2 diabetes and hypertension. "
        "Current medications include metformin 500 mg twice daily and atorvastatin 20 mg daily. "
        "Blood pressure was 146/92. Plan: continue metformin, reinforce lifestyle changes, "
        "repeat HbA1c in 3 months, and monitor renal function.",
        styles["Normal"],
    ))
    story.append(Spacer(1, 0.3 * inch))

    # Lab results table
    story.append(Paragraph("Laboratory Results", styles["Heading2"]))
    lab_data = [
        ["Test Name", "Result", "Units", "Reference Range"],
        ["HbA1c", "8.4", "%", "4.0 - 5.6"],
        ["Glucose (fasting)", "145", "mg/dL", "70 - 99"],
        ["Creatinine", "1.1", "mg/dL", "0.7 - 1.3"],
        ["Hemoglobin", "13.5", "g/dL", "12.0 - 16.0"],
        ["Cholesterol (total)", "242", "mg/dL", "< 200"],
    ]

    table = Table(lab_data, colWidths=[2.2 * inch, 1.2 * inch, 1.0 * inch, 1.6 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f7f6")]),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.3 * inch))

    # Vitals table
    story.append(Paragraph("Vital Signs", styles["Heading2"]))
    vitals_data = [
        ["Parameter", "Value", "Normal Range"],
        ["Blood Pressure", "146/92 mmHg", "< 120/80 mmHg"],
        ["Heart Rate", "78 bpm", "60 - 100 bpm"],
        ["Temperature", "98.6 F", "97.8 - 99.1 F"],
        ["Weight", "187 lbs", "-"],
    ]

    vtable = Table(vitals_data, colWidths=[2.2 * inch, 1.8 * inch, 2.0 * inch])
    vtable.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102033")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f7fb")]),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(vtable)

    doc.build(story)
    print(f"Created {path}")


if __name__ == "__main__":
    build_sample_pdf("sample_report.pdf")
