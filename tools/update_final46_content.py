from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn

SRC = Path(r"C:\Users\sanka\OneDrive\Documents\final46.docx")
OUT = Path(r"C:\Users\sanka\OneDrive\Documents\final46_UPDATED.docx")


def format_para(p, template=None):
    if template is not None:
        p.style = template.style
        p.alignment = template.alignment
        p.paragraph_format.line_spacing = template.paragraph_format.line_spacing
        p.paragraph_format.line_spacing_rule = template.paragraph_format.line_spacing_rule
        p.paragraph_format.space_before = template.paragraph_format.space_before
        p.paragraph_format.space_after = template.paragraph_format.space_after
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    for r in p.runs:
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        if r.font.size is None:
            r.font.size = Pt(12)


def insert_after(paragraph, text, bold=False):
    new_p = deepcopy(paragraph._p)
    paragraph._p.addnext(new_p)
    parent = paragraph._parent
    target = None
    for p in parent.paragraphs:
        if p._p is new_p:
            target = p
            break
    if target is None:
        return paragraph
    target.clear()
    target.style = paragraph.style
    target.alignment = paragraph.alignment
    target.paragraph_format.line_spacing = paragraph.paragraph_format.line_spacing
    target.paragraph_format.line_spacing_rule = paragraph.paragraph_format.line_spacing_rule
    run = target.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(12)
    format_para(target, paragraph)
    return target


doc = Document(SRC)

# Add small but useful implementation details after the Result Explanation Module.
anchor = None
for p in doc.paragraphs:
    if p.text.strip().startswith("The Result Explanation Module generates"):
        anchor = p
        break

if anchor is not None:
    additions = [
        ("5.5.7 Database Storage Module Implementation", True),
        ("The Database Storage Module stores every completed analysis as a MongoDB document. Each document contains the uploaded filename, timestamp, classification result, confidence score, risk score, risk level, action taken, metadata details, forensic scores, reasons, and heatmap path. This makes it possible for the admin dashboard to summarize uploads and review recent records.", False),
        ("5.5.8 Heatmap and Visualization Module Implementation", True),
        ("The Heatmap and Visualization Module supports the result page by showing the uploaded image along with visual forensic output. The heatmap helps explain which image regions may be suspicious. In the current project, this module supports transparency by connecting the technical forensic result with a user-understandable visual explanation.", False),
        ("5.5.9 Application Execution and Integration", True),
        ("The complete application is executed through the Flask backend using the command python backend/app.py. Once the server starts, the user opens http://127.0.0.1:5000 in the browser. The frontend pages, backend APIs, CNN model, forensic algorithms, and MongoDB storage operate together as a single end-to-end pre-upload prevention system.", False),
    ]
    current = anchor
    for text, bold in additions:
        current = insert_after(current, text, bold=bold)

# Fill and extend the reference table.
if len(doc.tables) >= 9:
    table = doc.tables[8]
    references = [
        ("[GON18]", "R. C. Gonzalez and R. E. Woods, Digital Image Processing, Pearson Education."),
        ("[GOO16]", "I. Goodfellow, Y. Bengio, and A. Courville, Deep Learning, MIT Press."),
        ("[VIO01]", "P. Viola and M. Jones, “Rapid Object Detection using a Boosted Cascade of Simple Features,” Proceedings of CVPR, 2001."),
        ("[TF26]", "TensorFlow Documentation, https://www.tensorflow.org/"),
        ("[OCV26]", "OpenCV Documentation, https://docs.opencv.org/"),
        ("[FLA26]", "Flask Documentation, https://flask.palletsprojects.com/"),
        ("[MON26]", "MongoDB Documentation, https://www.mongodb.com/docs/"),
        ("[PIL26]", "Pillow Documentation, https://pillow.readthedocs.io/"),
        ("[NUM26]", "NumPy Documentation, https://numpy.org/doc/"),
        ("[SCI26]", "SciPy Documentation, https://docs.scipy.org/doc/scipy/"),
        ("[EXF26]", "ExifRead Documentation, https://pypi.org/project/ExifRead/"),
    ]

    while len(table.rows) < len(references):
        table.add_row()

    for i, (code, ref) in enumerate(references):
        table.rows[i].cells[0].text = code
        table.rows[i].cells[1].text = ref
        for cell in table.rows[i].cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.name = "Times New Roman"
                    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
                    r.font.size = Pt(11)

doc.save(OUT)
print(OUT)
