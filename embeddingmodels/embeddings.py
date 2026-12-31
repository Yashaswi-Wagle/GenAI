from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv

load_dotenv()
embeddings = OpenAIEmbeddings(
    model = "text-embedding-3-large",
    dimensions = 64
)

model = embeddings.embed_query("How are you?")

print(model)

#Haven't got openai API key