#standard library
import os
import numpy
import json


#third-party library
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"), #ollama serve
    api_key=os.getenv("API_KEY")
)

def get_embedding(text):
    response = client.embeddings.create(
        model=os.getenv("EMBED_MODEL"),
        input=text
    )
    return response.data[0].embedding
def cosine_similarity(A, B):
    dot_prod = numpy.dot(A, B)
    norm_a = numpy.linalg.norm(A)
    norm_b = numpy.linalg.norm(B)
    return dot_prod/(norm_a*norm_b)

text1 = "Python is a programming langugage."
text2 = "Python is used to write AI related code snippets."
text3 = "I eat apples everuy morning."

embedding1 = get_embedding(text1)
embedding2 = get_embedding(text2)
embedding3 = get_embedding(text3)

similarity12 = cosine_similarity(embedding1, embedding2)
similarity13 = cosine_similarity(embedding1, embedding3)
similarity23 = cosine_similarity(embedding3, embedding2)

print("Similarity between embedding 1 and 2", similarity12)
print("Similarity between embedding 1 and 3", similarity13)
print("Similarity between embedding 2 and 3", similarity23)

