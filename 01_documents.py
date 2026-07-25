from pathlib import Path
from pypdf import PdfReader

# مجلد ملفات PDF
DOCS_FOLDER = "docs"


def load_documents():
    documents = []

    pdf_files = Path(DOCS_FOLDER).glob("*.pdf")

    for pdf in pdf_files:
        print(f"Reading: {pdf.name}")

        reader = PdfReader(pdf)

        text = ""

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        documents.append({
            "file_name": pdf.name,
            "text": text
        })

    return documents


if __name__ == "__main__":
    docs = load_documents()

    print("=" * 50)
    print(f"Total Documents : {len(docs)}")

    for doc in docs:
        print(f"{doc['file_name']} --> {len(doc['text'])} Characters")