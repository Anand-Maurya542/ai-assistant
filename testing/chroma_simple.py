import chromadb
#standard library
import os
import json


#third-party library
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()
client = OpenAI(
    base_url=os.getenv("BASE_URL"), #ollama serve
    api_key=os.getenv("API_KEY")
)

EMBED_MODEL = os.getenv("EMBED_MODEL")

def get_embedding(text):
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )
    return response.data[0].embedding

chunks = {
    "c01": "Leave Policy - Maternity and Paternity Leave\nMaternity leave is 26 weeks of paid leave. Paternity leave is 10 working days and must be taken within 3 months of the child's birth.",
    "c02": "Medical Policy - Maternity Cover\nHospitalization for childbirth is covered up to 75,000 rupees. The maternity cover starts after 9 months of service.",
    "c03": "Travel Expense - Reimbursement\nSubmit expense claims within 30 days of the trip with all receipts attached. Approved claims are reimbursed within 7 working days.",
    "c04": "Tech Docs - Deployment Windows\nProduction deployments are allowed on Tuesdays and Thursdays between 11 AM and 4 PM. There are no deployments on Fridays."
}

ids = list(chunks.keys())
documents = list(chunks.values())

embeddings = []
for doc in documents:
    embedding = get_embedding(doc)
    embeddings.append(embedding)

chroma = chromadb.PersistentClient(path="./chromaDdbStorage")

zorvex_collection = chroma.get_or_create_collection(
    name="zorvex_technology",
    configuration={
        "hnsw":{
            "space":"cosine",
        }
    }
)



zorvex_collection.upsert(
   ids=ids,
   documents=documents,
   embeddings=embeddings
)

query = "When is the production deployment allowecd."
query_embedding = get_embedding(query)
results = zorvex_collection.query(
    query_embeddings=[query_embedding],
    n_results=1
)
print(results)

