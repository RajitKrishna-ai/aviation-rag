from pypdf import PdfReader

def load_pdf(path: str) -> str:
    reader= PdfReader(path)

    full_text= ""
    for page in reader.pages:
        full_text += page.extract_text() + "\n"
    return full_text


def chunk_text(text:str, chunk_size:int = 1000, overlap:int =200) -> list[str]:
    chunks= []
    start =0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks

if __name__ == "__main__":
    text = load_pdf("data/phak.pdf")
    print(f"loaded {len(text)} characters")
    # print(text[:500])
    chunks = chunk_text(text)
    print(f"split into {len(chunks)} chunks")
    print("first chunk", chunks[0])
    print("Seconf chunk (should overlap the first): \n", chunks[1])