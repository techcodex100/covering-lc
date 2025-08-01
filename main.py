from fastapi import FastAPI, Response
from pydantic import BaseModel
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from io import BytesIO
import os
import threading

app = FastAPI()
lock = threading.Lock()

COUNTER_FILE = "counter.txt"
BACKGROUND_IMAGE_PATH = "collection lc.png"  # Background image path

class FormData(BaseModel):
    date: str
    name: str
    address: str
    lc_no: str
    lc_date: str
    bank_name_place: str
    shipping_bill_no: str

    Bill_of_exchange_original : str
    Bill_of_exchange_copies: str
    invoice_original:str
    invoice_copies:str
    packing_original: str
    packing_copies: str
    bl_original: str
    bl_copies: str
    coo_original: str
    coo_copies: str
    

    company: str
    signature: str
    show_grid: bool = False

def get_next_counter():
    with lock:
        if not os.path.exists(COUNTER_FILE):
            with open(COUNTER_FILE, "w") as f:
                f.write("1")
            return 1
        with open(COUNTER_FILE, "r+") as f:
            count = int(f.read())
            f.seek(0)
            f.write(str(count + 1))
            f.truncate()
            return count



@app.post("/generate-pdf/")
async def generate_pdf(data: FormData):
    pdf_number = get_next_counter()
    filename = f"covering_letter_{pdf_number}.pdf"

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Background
    bg = ImageReader(BACKGROUND_IMAGE_PATH)
    c.drawImage(bg, 0, 0, width=width, height=height)

    if data.show_grid:
        draw_grid(c)

    c.setFont("Helvetica", 12)

    # ⬆️ Top fields
    c.drawString(110, 775, f"Date: {data.date}")
    c.drawString(80, 725, data.name)
    c.drawString(180, 725, data.address)
    c.drawString(400, 655, data.lc_no)
    c.drawString(110, 620, data.lc_date)
    c.drawString(240, 620, data.bank_name_place)
    c.drawString(100, 540, data.shipping_bill_no)

    # 📄 Originals and Copies Table (5 rows)
    y_start = 465
    line_gap = 16

    #c.setFont("Helvetica-Bold", 12)
    #c.drawString(300, y_start + 20, "Document")
    #c.drawString(320, y_start + 20, "Original")
    #c.drawString(400, y_start + 20, "Copies")
    c.setFont("Helvetica", 12)

    documents = [
        ("Invoice", data.invoice_original, data.invoice_copies),
        ("Packing List", data.packing_original, data.packing_copies),
        ("Bill of Lading", data.bl_original, data.bl_copies),
        ("Certificate of Origin", data.coo_original, data.coo_copies),
        ("Bill of Exchange", data.Bill_of_exchange_original, data.Bill_of_exchange_copies)
    ]

    for i, (doc, orig, copy) in enumerate(documents):
        y = y_start - i * line_gap
        #c.drawString(300, y, doc)
        c.drawString(320, y, orig)
        c.drawString(400, y, copy)

    # Company & Signature
    c.drawString(80, 200, data.company)
    c.drawString(100, 120, data.signature)

    c.showPage()
    c.save()
    buffer.seek(0)

    return Response(content=buffer.read(), media_type="application/pdf", headers={
        "Content-Disposition": f"attachment; filename={filename}"
    })
