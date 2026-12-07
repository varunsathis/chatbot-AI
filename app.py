
from flask import Flask, render_template, jsonify, request
from src.helper import download_hugging_face_embeddings
from langchain_pinecone import PineconeVectorStore
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from src.prompt import system_prompt
import os

app = Flask(__name__)

# Load environment variables
load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Check API keys
if not PINECONE_API_KEY or not GOOGLE_API_KEY:
    raise ValueError(
        "Missing PINECONE_API_KEY or GOOGLE_API_KEY in your .env file"
    )

os.environ["PINECONE_API_KEY"] = PINECONE_API_KEY
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

# Load embeddings
print("Loading Hugging Face embeddings...")

embeddings = download_hugging_face_embeddings()

# Connect to existing Pinecone index
index_name = "chatbot"

print("Connecting to Pinecone...")

docsearch = PineconeVectorStore.from_existing_index(
    index_name=index_name,
    embedding=embeddings
)

retriever = docsearch.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 3}
)

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.8-flash",
    temperature=0.4,
    max_output_tokens=500,
)

# Create RAG prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}"),
])

# Create retrieval chain
question_answer_chain = create_stuff_documents_chain(
    llm,
    prompt
)

rag_chain = create_retrieval_chain(
    retriever,
    question_answer_chain
)

print("Chola AI is ready!")


# Home page
@app.route("/")
def index():
    return render_template("index.html")


# New frontend API endpoint
@app.route("/chat", methods=["POST"])
def chat_api():

    try:
        data = request.get_json(silent=True) or {}

        msg = data.get("message", "").strip()

        if not msg:
            return jsonify({
                "reply": "Please enter a question about Raja Raja Chola."
            }), 400

        print("User:", msg)

        response = rag_chain.invoke({
            "input": msg
        })

        answer = response.get(
            "answer",
            "I couldn't find an answer in the historical documents."
        )

        print("Chola AI:", answer)

        return jsonify({
            "reply": answer
        })

    except Exception as e:

        print("Chat error:", str(e))

        return jsonify({
            "reply": "Sorry, something went wrong while processing your question."
        }), 500


# Keep your old endpoint working
@app.route("/get", methods=["POST"])
def old_chat():

    try:
        msg = request.form.get("msg", "").strip()

        if not msg:
            return "Please enter a question.", 400

        response = rag_chain.invoke({
            "input": msg
        })

        return str(response["answer"])

    except Exception as e:
        print("Error:", str(e))
        return "Something went wrong. Please try again.", 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, debug=False)


