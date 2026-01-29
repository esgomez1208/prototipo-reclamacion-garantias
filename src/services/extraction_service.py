from src.adapters.pdf_reader import extract_text_from_pdf
from src.domain.models import ExtractedFields
from src.utils.regexes import RADICADO_RE, FECHA_RE, first_match

def extract_fields(pdf_bytes: bytes) -> tuple[str, ExtractedFields]:
    text = extract_text_from_pdf(pdf_bytes)

    fields = ExtractedFields(
        radicado=first_match(RADICADO_RE, text),
        fecha_providencia=first_match(FECHA_RE, text),

        juzgado=None,
        demandante=None,
        demandado=None, 
    )
    return text, fields
