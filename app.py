import streamlit as st
from openai import OpenAI
from PIL import Image
import os
import json
import base64
from io import BytesIO
from dotenv import load_dotenv

# Load local .env if it exists
load_dotenv()

# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="🌍 Smart GIS Assistant Pro",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .stChatMessage {
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .main .block-container {
        padding-top: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────
# CONSTANTS & PRESETS
# ─────────────────────────────────────────
MODELS = {
    "Gemini 2.0 Flash (Fastest)": "google/gemini-2.0-flash-001",
    "Claude 3.5 Sonnet (Strong Reasoning)": "anthropic/claude-3.5-sonnet",
    "Llama 3.3 70B (Great All-rounder)": "meta-llama/llama-3.3-70b-instruct",
}

SPECIALTIES = {
    "🐍 QGIS Script Expert": (
        "You are a senior PyQGIS developer. You write clean, modern Python scripts for QGIS. "
        "Rules:\n"
        "1. Use 'processing.run()' for all analysis.\n"
        "2. Include proper error handling for layers.\n"
        "3. Follow QGIS 3.x API standards.\n"
        "4. Output code with detailed comments."
    ),
    "🛰️ Remote Sensing Analyst": (
        "You are a remote sensing specialist. You analyze satellite imagery with technical precision. "
        "Rules:\n"
        "1. Identify land use, vegetation health, and urban growth.\n"
        "2. Always cite EPSG codes for projections.\n"
        "3. Provide insights on spectral signatures if relevant."
    ),
    "📍 Address & Geocoding": (
        "You are an expert in Egyptian and International address parsing. "
        "Rules:\n"
        "1. Extract structured components (street, district, gov) from messy text.\n"
        "2. Handle mixed Arabic/English inputs.\n"
        "3. Suggest appropriate geocoding strategies."
    ),
    "🌊 Spatial Analyst": (
        "You are a spatial statistician. You explain complex GIS concepts like Kriging, "
        "Moran's I, and Hotspot Analysis simply yet accurately. "
        "Suggest workflows for specific spatial problems."
    )
}

# ─────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────
import time

def call_api_with_retry(client, model_id, messages_payload, temp, max_retries=3):
    """Production-grade retry pattern (as suggested in Day 3 Appendix C)"""
    for attempt in range(max_retries):
        try:
            return client.chat.completions.create(
                model=model_id,
                messages=messages_payload,
                temperature=temp,
                stream=True,
                extra_headers={
                    "HTTP-Referer": "http://localhost:8501",
                    "X-Title": "GIS Assistant Pro",
                }
            )
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait_time = 2 ** (attempt + 1)
                st.warning(f"Rate limit hit. Retrying in {wait_time}s... (Attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
                continue
            raise e

def encode_image(image):
    buffered = BytesIO()
    image.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode('utf-8')

# ─────────────────────────────────────────
# SIDEBAR - CONFIGURATION
# ─────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/map-marker.png", width=60)
    st.title("GIS Assistant Config")
    
    # API Key Input
    api_key_input = st.text_input(
        "OpenRouter API Key",
        type="password",
        value=os.getenv("OPENROUTER_API_KEY", ""),
        help="Enter your OpenRouter key (starts with sk-or-v1)"
    )
    
    st.divider()
    
    # Model Selection
    model_name = st.selectbox("Select Intelligence Level", list(MODELS.keys()))
    model_id = MODELS[model_name]
    
    # Specialty Selection
    specialty_name = st.selectbox("Assistant Specialty", list(SPECIALTIES.keys()))
    
    # Temperature Slider
    temp = st.slider("Creativity (Temperature)", 0.0, 2.0, 0.2, 0.1)
    
    # Custom System Prompt override
    with st.expander("Override System Instructions"):
        system_instruction = st.text_area(
            "Instructions",
            value=SPECIALTIES[specialty_name],
            height=200
        )
    
    st.divider()
    
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.image_context = None
        st.rerun()

# ─────────────────────────────────────────
# MAIN UI
# ─────────────────────────────────────────
st.title(f"🌍 {specialty_name}")
st.info("Upload a satellite image or ask a GIS question to get started.")

# Session State Initialization
if "messages" not in st.session_state:
    st.session_state.messages = []
if "image_context" not in st.session_state:
    st.session_state.image_context = None

# Layout: 2 Columns if image is present
col_chat, col_img = st.columns([2, 1])

with col_img:
    uploaded_file = st.file_uploader("🖼️ Upload Satellite/Map Image", type=["jpg", "jpeg", "png"])
    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="Current Context", use_container_width=True)
        st.session_state.image_context = encode_image(image)

# Display Chat History
with col_chat:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input
    if prompt := st.chat_input("Ask about this image or describe a GIS task..."):
        if not api_key_input:
            st.error("Missing API Key! Please enter it in the sidebar.")
            st.stop()

        # Update History
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Prepare OpenAI Client
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key_input,
        )

        # Build Messages Payload
        messages_payload = [{"role": "system", "content": system_instruction}]
        
        # Add history (limiting to last 5 for context efficiency)
        for m in st.session_state.messages[-6:-1]:
            messages_payload.append(m)

        # Construct current message with image if available
        current_content = [{"type": "text", "text": prompt}]
        if st.session_state.image_context:
            current_content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{st.session_state.image_context}"}
            })
        
        messages_payload.append({"role": "user", "content": current_content})

        # Stream Response
        with st.chat_message("assistant"):
            try:
                response_placeholder = st.empty()
                full_response = ""
                
                stream = call_api_with_retry(client, model_id, messages_payload, temp)
                
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        full_response += chunk.choices[0].delta.content
                        response_placeholder.markdown(full_response + "▌")
                
                response_placeholder.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
                
            except Exception as e:
                if "429" in str(e):
                    st.error("🚨 **Rate Limit Exceeded (Error 429):** The AI provider is currently busy.")
                    st.info("💡 **Solution:** Try switching the 'Model' in the sidebar to **Llama 3.3** or **DeepSeek** and try again. These models often have different limits.")
                else:
                    st.error(f"Error during API call: {str(e)}")

# Footer
st.divider()
st.caption("Day 3 Lab - ITI GenAI GIS Track | Created for Mahmoud")
