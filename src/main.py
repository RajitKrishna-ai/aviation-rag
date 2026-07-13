from pypdf import PdfReader

def load_pdf(path: str) -> str:
    reader= PdfReader(path)

    full_text= ""
    for page in reader.pages:
        full_text += page.extract_text() + "\n"
    return full_text

if __name__ == "__main__":
    text = load_pdf("data/phak.pdf")
    print(f"loaded {len(text)} characters")
    print(text[:500])