from pathlib import Path
from zipfile import BadZipFile, ZipFile

import pymupdf
from docx import Document
from docx.opc.exceptions import PackageNotFoundError


class InvalidDocument(Exception):
    pass


def validate_document(path: Path, extension: str) -> None:
    if extension == ".pdf":
        with path.open("rb") as file:
            if file.read(5) != b"%PDF-":
                raise InvalidDocument("Invalid PDF file")
        return

    if extension == ".docx":
        try:
            with ZipFile(path) as archive:
                names = set(archive.namelist())
                if (
                    "[Content_Types].xml" not in names
                    or "word/document.xml" not in names
                ):
                    raise InvalidDocument("Invalid DOCX file")
        except BadZipFile as exc:
            raise InvalidDocument("Invalid DOCX file") from exc
        return

    raise InvalidDocument("Only PDF and DOCX files are supported")


def extract_pdf(path: Path) -> str:
    try:
        with pymupdf.open(path) as document:
            return "\n\n".join(
                page.get_text("text", sort=True) for page in document
            ).strip()
    except (pymupdf.FileDataError, RuntimeError) as exc:
        raise InvalidDocument("The PDF is damaged or unreadable") from exc


def extract_docx(path: Path) -> str:
    try:
        document = Document(path)
    except (PackageNotFoundError, ValueError, KeyError) as exc:
        raise InvalidDocument("The DOCX file is damaged or unreadable") from exc

    paragraphs = [
        paragraph.text.strip()
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    tables = []
    for table in document.tables:
        for row in table.rows:
            values = [cell.text.strip() for cell in row.cells]
            row_text = " | ".join(values).strip()
            if row_text:
                tables.append(row_text)

    return "\n\n".join([*paragraphs, *tables]).strip()


def extract_text(path: Path, extension: str) -> str:
    if extension == ".pdf":
        return extract_pdf(path)

    if extension == ".docx":
        return extract_docx(path)

    raise InvalidDocument("Unsupported document type")
