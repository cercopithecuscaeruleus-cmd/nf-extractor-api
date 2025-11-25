from fastapi import FastAPI
from pydantic import BaseModel
import base64
import pytesseract
from pdf2image import convert_from_bytes
import re

app = FastAPI()

class PDFPayload(BaseModel):
    filename: str
    content_base64: str

@app.post("/extract_nf")
def extract_nf(data: PDFPayload):
    # Decode PDF
    pdf_bytes = base64.b64decode(data.content_base64)

    # Convert PDF pages to images
    images = convert_from_bytes(pdf_bytes)

    # OCR all pages
    text = ""
    for img in images:
        text += pytesseract.image_to_string(img, lang="por")

    # Clean text
    raw = text.replace("\n", " ").replace("  ", " ")

    # Regex extractions
    cnpj = re.findall(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", raw)
    valor = re.findall(r"R\$ ?[\d\.\,]+", raw)
    data_emissao = re.findall(r"\d{2}/\d{2}/\d{4}", raw)
    cod_servico = re.findall(r"\d{2}\.\d{2}|\d{4,8}", raw)

    return {
        "texto_bruto": raw,
        "cnpj": cnpj[0] if cnpj else None,
        "valor": valor[0] if valor else None,
        "data_emissao": data_emissao[0] if data_emissao else None,
        "codigo_servico": cod_servico[0] if cod_servico else None
    }