from pypdf import PdfReader
import chromadb
from dotenv import load_dotenv
from groq import Groq
from fastapi import FastAPI
from pydantic import BaseModel
load_dotenv()
import os
print("DEBUG - key present:", bool(os.getenv("GROQ_API_KEY")))
print("DEBUG - key length:", len(os.getenv("GROQ_API_KEY") or ""))
client = Groq()

app= FastAPI()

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


def answer_question(collection, question :str, n_results:int=3) -> str:
    results = collection.query(
        query_texts= [question],
        n_results= n_results
    )
    retrieved_chunks = results["documents"][0]
    context = "\n\n....\n\n". join(retrieved_chunks)

    prompt = f"""Answer the question only using the context below.
    If The answer is not there , just say i dont know - dont make up the answers.

context : {context}

question :{question}
            """
    
    response = client.chat.completions.create(
        model = "llama-3.3-70b-versatile",
        max_tokens= 500,
        messages = [{"role":'user', 'content':prompt}]
    )
    return response.choices[0].message.content


print("Loading pdf and  building vector store... this may take time ")
text = load_pdf('data/phak.pdf')
chunks = chunk_text(text)
collection= build_vector_store(chunks)

print(f"Ready .{len(chunks)} chunks loaded")

class QuestionRequest(BaseModel):
    question : str

class AnswerResponse(BaseModel):
    answer : str

@app.post("/ask", response_model= AnswerResponse)
def ask(request :QuestionRequest):
    answer = answer_question(collection, request.question)
    return AnswerResponse(answer= answer)