from pypdf import PdfReader
import chromadb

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

def build_vector_store(chunk:list[str]):
    client = chromadb.Client()
    collection = client.create_collection(name= "Aviation_docs")

    ids = [f"chunk_{i}" for i in range(len(chunks))]

    collection.add(
        documents= chunks,
        ids= ids
    )
    return collection

if __name__ == "__main__":
    text = load_pdf("data/phak.pdf")
    print(f"loaded {len(text)} characters")
    # print(text[:500])
    chunks = chunk_text(text)
    print(f"split into {len(chunks)} chunks")
    
    collection = build_vector_store(chunks)
    print(f"stored{collection.count()} chunks in vectore store")