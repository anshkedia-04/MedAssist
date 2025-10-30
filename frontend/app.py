import streamlit as st
import requests
import json
from datetime import datetime
import time

# === CONFIG ===
st.set_page_config(
    page_title="MedAssist XR - AI Health Assistant",
    page_icon="🏥",
    layout="wide",
)

# === CUSTOM CSS ===
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #000000;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #222222;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        color: #000000;
        animation: fadeIn 0.5s;
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: 20%;
    }
    .bot-message {
        background-color: #f5f5f5;
        margin-right: 20%;
    }
    .suggestion-chip {
        display: inline-block;
        padding: 0.5rem 1rem;
        margin: 0.25rem;
        background-color: #1f77b4;
        color: white;
        border-radius: 20px;
        cursor: pointer;
        font-size: 0.9rem;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .emergency-banner {
        background-color: #ff4444;
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        font-weight: bold;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# === SESSION STATE ===
if "messages" not in st.session_state:
    st.session_state.messages = []
if "conversation_context" not in st.session_state:
    st.session_state.conversation_context = []

# === BACKEND URL ===
API_BASE_URL = "http://127.0.0.1:8000"

# === API KEYS ===
GEOAPIFY_API_KEY = "aed529cdbbfb43f98173d08f1e49b10a"


# === FUNCTION: Send Message to FastAPI ===
def send_message(message: str):
    """Send message to FastAPI backend"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/chat",
            json={
                "message": message,
                "context": st.session_state.conversation_context
            },
            timeout=10
        )

        if response.status_code == 200:
            return response.json()
        else:
            return {
                "response": "⚠️ Server Error. Try again later.",
                "suggestions": [],
                "category": "error"
            }
    except requests.exceptions.ConnectionError:
        return {
            "response": "⚠️ Cannot connect to backend. Please ensure FastAPI is running.",
            "suggestions": ["Restart backend", "Check server port (8000)"],
            "category": "connection_error"
        }


# === FUNCTION: Find Nearby Doctors using GEOAPIFY ===
def find_doctors(location="Mumbai", specialty=None):
    """Find nearby doctors using Geoapify API"""
    try:
        query = "doctor"
        if specialty:
            query = f"doctor {specialty}"

        url = f"https://api.geoapify.com/v2/places?categories=healthcare.doctor&text={query} {location}&limit=5&apiKey={GEOAPIFY_API_KEY}"
        res = requests.get(url, timeout=10)
        data = res.json()

        if not data.get("features"):
            return "⚕️ No doctors found nearby. Try a different location or specialty."

        result = "🏥 **Nearby Specialists:**\n\n"
        for place in data["features"]:
            props = place["properties"]
            name = props.get("name", "Unnamed Clinic")
            address = props.get("formatted", "Address not available")
            result += f"- **{name}** — 📍 {address}\n"

        return result

    except Exception as e:
        return f"❌ Error fetching doctor info: {str(e)}"


# === SIDEBAR ===
with st.sidebar:
    st.markdown("### 🏥 MedAssist XR")
    st.markdown("Your AI Health Companion")
    st.markdown("---")
    st.markdown("#### ⚙️ Features")
    st.markdown("""
    - 🩺 Symptom Analysis  
    - 📊 Lab Report Interpretation  
    - 👨‍⚕️ Doctor Finder  
    - 💊 Health Tips  
    - 🔍 Test Explanations  
    """)
    st.markdown("---")
    if st.button("🆕 New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.conversation_context = []
        st.rerun()


# === MAIN HEADER ===
st.markdown("<div class='main-header'>🏥 MedAssist XR</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-header'>AI-Powered Multimodal Health Assistant</div>", unsafe_allow_html=True)

# === CHAT CONTAINER ===
chat_container = st.container()

with chat_container:
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f"<div class='chat-message user-message'>👤 <b>You:</b><br>{msg['content']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='chat-message bot-message'>🤖 <b>MedAssist:</b><br>{msg['content']}</div>", unsafe_allow_html=True)
            if "suggestions" in msg and msg["suggestions"]:
                st.markdown("**Suggestions:**")
                cols = st.columns(len(msg["suggestions"]))
                for i, suggestion in enumerate(msg["suggestions"]):
                    with cols[i]:
                        unique_key = f"suggestion_{len(st.session_state.messages)}_{i}_{time.time()}"
                        if st.button(suggestion, key=unique_key):
                            st.session_state.user_input = suggestion
                            st.rerun()

# === QUICK START ===
if not st.session_state.messages:
    st.markdown("### 🚀 Quick Start")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("🤒 Check Symptoms", use_container_width=True):
            user_input = "I have symptoms and need help"
            st.session_state.messages.append({"role": "user", "content": user_input})
            response = send_message(user_input)
            st.session_state.messages.append({
                "role": "assistant",
                "content": response["response"],
                "suggestions": response.get("suggestions", []),
                "category": response.get("category", "")
            })
            st.rerun()

    with col2:
        if st.button("📊 Explain Report", use_container_width=True):
            user_input = "I want to understand my lab report"
            st.session_state.messages.append({"role": "user", "content": user_input})
            response = send_message(user_input)
            st.session_state.messages.append({
                "role": "assistant",
                "content": response["response"],
                "suggestions": response.get("suggestions", []),
                "category": response.get("category", "")
            })
            st.rerun()

    with col3:
        if st.button("👨‍⚕️ Find Doctor", use_container_width=True):
            location = st.text_input("Enter your city or area:")
            specialty = st.text_input("Enter specialty (optional):", key="find_doc_spec")
            if st.button("🔍 Search", key="search_button"):
                with st.spinner("Searching nearby doctors..."):
                    result = find_doctors(location, specialty)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result,
                        "suggestions": ["Search another city", "Find specialist"],
                        "category": "doctor_search"
                    })
                    st.rerun()

    with col4:
        if st.button("💡 Health Tips", use_container_width=True):
            user_input = "Give me some general health advice"
            st.session_state.messages.append({"role": "user", "content": user_input})
            response = send_message(user_input)
            st.session_state.messages.append({
                "role": "assistant",
                "content": response["response"],
                "suggestions": response.get("suggestions", []),
                "category": response.get("category", "")
            })
            st.rerun()

# === CHAT INPUT ===
st.markdown("---")
user_input = st.chat_input("Type your health query or paste lab results here...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    if "find doctor" in user_input.lower():
        with st.spinner("Fetching nearby doctors..."):
            response_text = find_doctors("Mumbai")
            response = {
                "response": response_text,
                "suggestions": ["Find specialists in another area", "Show hospital list"],
                "category": "doctor_search"
            }
    else:
        with st.spinner("🤔 Thinking..."):
            response = send_message(user_input)
            time.sleep(0.5)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response["response"],
        "suggestions": response.get("suggestions", []),
        "category": response.get("category", "")
    })

    st.session_state.conversation_context.append({
        "user": user_input,
        "assistant": response["response"],
        "timestamp": datetime.now().isoformat()
    })
    st.rerun()

# === FOOTER ===
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("🏥 **MedAssist XR v1.0**")
with col2:
    st.markdown("Made with ❤️ for better healthcare")
with col3:
    st.markdown("🔒 Your health data is private")
