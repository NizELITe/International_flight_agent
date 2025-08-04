
import os
import json
import streamlit as st
import google.generativeai as genai

from langchain_google_genai import GoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from langchain.chains import RetrievalQA
from langchain.agents import Tool, initialize_agent
from langchain.agents.agent_types import AgentType
import re

# --- 🔑 Gemini API Setup ---
#please input api key here
API_KEY = ""
os.environ["GOOGLE_API_KEY"] = API_KEY
genai.configure(api_key=API_KEY)

# --- 📄 Document Loading ---
def load_visa_docs():
    with open("knowledge_base.md", "r") as f:
        content = f.read()
    return [Document(page_content=content)]

# --- 🧠 Embeddings ---
def embed_docs():
    docs = load_visa_docs()
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    vectorstore = FAISS.from_documents(docs, embeddings)
    vectorstore.save_local("visa_faiss_index")

# --- 🔁 Retrieval QA Chain ---
def get_visa_qa_chain():
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    vectorstore = FAISS.load_local("visa_faiss_index", embeddings, allow_dangerous_deserialization=True)
    llm = GoogleGenerativeAI(model="gemini-2.0-flash", temperature=0)

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=vectorstore.as_retriever(),
        return_source_documents=True
    )
    return qa_chain

# --- 🛫 Flight Search Logic ---
def load_flights():
    with open("flights.json", "r") as f:
        return json.load(f)

def parse_flight_query(query):
    query = query.lower()
    from_city, to_city = None, None

    match = re.search(r'from\s+(\w+)\s+to\s+(\w+)', query)
    if match:
        from_city, to_city = match.group(1), match.group(2)

    if not from_city or not to_city:
        match = re.search(r'(\w+)\s+to\s+(\w+)', query)
        if match:
            from_city, to_city = match.group(1), match.group(2)

    if not from_city:
        match = re.search(r'from\s+(\w+)', query)
        if match:
            from_city = match.group(1)

    if not to_city:
        match = re.search(r'to\s+(\w+)', query)
        if match:
            to_city = match.group(1)

    if not from_city or not to_city:
        raise ValueError("Could not extract both origin and destination cities from query.")

    result = {"from": from_city.capitalize(), "to": to_city.capitalize()}

    if "star alliance" in query:
        result["alliance"] = "Star Alliance"
    if "august" in query:
        result["month"] = "08"
    if "avoid overnight" in query:
        result["avoid_overnight"] = True

    return result

def search_flights(query: str) -> str:
    flights = load_flights()
    try:
        criteria = parse_flight_query(query)
    except Exception as e:
        return str(e)

    matched = []
    for flight in flights:
        if criteria.get("from") and flight["from"] != criteria["from"]:
            continue
        if criteria.get("to") and flight["to"] != criteria["to"]:
            continue
        if criteria.get("alliance") and flight["alliance"] != criteria["alliance"]:
            continue
        if criteria.get("month") and not flight["departure_date"].startswith("2024-08"):
            continue
        matched.append(flight)

    if not matched:
        return "No flights matched your search."

    return "\n\n".join([
        f"{f['airline']} from {f['from']} to {f['to']} on {f['departure_date']} (${f['price_usd']})"
        for f in matched
    ])

# --- ⚙️ Agent Setup ---
def setup_agent():
    llm = GoogleGenerativeAI(model="gemini-2.0-flash", temperature=0)
    tools = [
        Tool(name="Flight Search", func=search_flights, description="Find flights in our database."),
        Tool(
            name="Visa QA",
            func=lambda q: get_visa_qa_chain().invoke({"query": q})["result"],
            description="Visa/refund-related questions"
        )
    ]
    return initialize_agent(tools=tools, llm=llm, agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION)


import re
# --- 📑 Response Formatting ---
def format_flight_info(response):
    # If it's not a string, return error
    if not isinstance(response, str):
        return "⚠️ Invalid response format."

    # Check if it contains a price and date
    price_pattern = re.compile(r"(\d{3,4}).*?(\d{4}-\d{2}-\d{2}).*?(?:with)?\s*([A-Za-z\s]+)")
    matches = price_pattern.findall(response)

    if matches:
        formatted_flights = []
        for match in matches:
            price, date, airline = match
            formatted_flights.append(f"✈️ {airline.strip()} - 💸 ${price} on 📅 {date}")
        return "\n".join(formatted_flights)
    
    # If not a flight info, just return the original response as-is
    return f"📌 {response.strip()}"


# --- 🌐 Streamlit UI ---
st.set_page_config(page_title="🧳 TravelBot", page_icon="✈️")

st.title("🧳 TravelBot Assistant")
st.markdown("Ask me about **flights** ✈️ or **visa/refund policies** 🛂")

if not os.path.exists("visa_faiss_index"):
    with st.spinner("🔄 Generating embeddings..."):
        embed_docs()
        st.success("✅ Knowledge base embedded!")

agent = setup_agent()

query = st.text_input("💬 Your question:", placeholder="E.g. Can I cancel a non-refundable ticket?")
if st.button("🔍 Ask") and query:
    with st.spinner("Thinking..."):
        try:
            response = agent.invoke(query)
            #formatted_output = format_flight_info(response)
            raw_output = response['output']  # extract the actual string
            formatted_output = format_flight_info(raw_output)

            st.markdown("### 💡 Answer:")
            st.success(formatted_output)
        except Exception as e:
            st.error(f"❌ Error: {e}")
