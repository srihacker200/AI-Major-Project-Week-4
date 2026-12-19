from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


OUT = Path(__file__).resolve().parent / "medical_documents"
OUT.mkdir(exist_ok=True)

CONTENT = {
    "health_literacy.pdf": [
        "Health Literacy and Reliable Information",
        "Health literacy is the ability to find, understand, and use health information when making decisions. Clear communication supports informed conversations between people and healthcare professionals.",
        "Health information should be evaluated by checking who created it, when it was updated, what evidence it cites, and whether it applies to the question being asked. A single online source may not provide enough context for an individual decision.",
        "A general education tool can explain concepts and help organize questions. It cannot examine a person, review their complete medical history, or replace advice from a qualified clinician.",
    ],
    "sleep_and_wellbeing.pdf": [
        "Sleep and General Wellbeing",
        "Sleep is a recurring biological state that supports many normal body and brain functions. Sleep patterns can vary with age, health, work schedules, and individual circumstances.",
        "A regular daily routine and a comfortable sleep environment may support healthy sleep habits. These general practices are educational suggestions and are not a treatment for a sleep disorder.",
        "Persistent difficulty sleeping, severe daytime sleepiness, or concerns about a possible health condition should be discussed with a healthcare professional. Individual assessment may be needed to understand causes and options.",
    ],
    "medication_information_safety.pdf": [
        "Understanding Medication Information Safely",
        "Medication labels and patient information leaflets provide details such as product identity, ingredients, warnings, storage directions, and instructions supplied by the responsible health authority or manufacturer.",
        "People should read the information provided with their own medicine and ask a pharmacist or prescriber when anything is unclear. The appropriate medicine and dose depend on the person and the product; a general-purpose assistant must not select or change an individual's dose.",
        "Do not start, stop, share, or change a prescribed medicine based only on a general online response. Contact a pharmacist or prescribing professional for personal medication questions. In a suspected poisoning or overdose, contact local emergency services or an appropriate poison information service immediately.",
    ],
}


def create_document(filename, paragraphs):
    styles = getSampleStyleSheet()
    story = []
    story.append(Paragraph(paragraphs[0], styles["Title"]))
    story.append(Spacer(1, 16))
    for paragraph in paragraphs[1:]:
        story.append(Paragraph(paragraph, styles["BodyText"]))
        story.append(Spacer(1, 12))
    SimpleDocTemplate(str(OUT / filename), pagesize=letter).build(story)
    print(OUT / filename)


for filename, paragraphs in CONTENT.items():
    create_document(filename, paragraphs)
