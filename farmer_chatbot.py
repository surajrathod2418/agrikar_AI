"""
🌾 Farmer Enquiry Chatbot - Powered by Google Gemini LLM

A Streamlit chatbot that answers farmers' questions about:
- Soil types and analysis
- Plant/crop recommendations (Ramphal, Lakshmanaphala, Wood Apple)
- Leaf disease detection & cures
- Karnataka district soil data
- Nutritional & marketing insights
- Cultivation practices

Requires a Google Gemini API key. Get one free at:
https://aistudio.google.com/app/apikey

Set the key as an environment variable GEMINI_API_KEY OR paste it in the sidebar.
"""

import streamlit as st
import os
import json

# ------------------------------------------------------------------
# Page Configuration (only set when running standalone)
# ------------------------------------------------------------------
def configure_page():
    st.set_page_config(
        page_title="🌾 Krushi Sahayak - Farmer Chatbot",
        page_icon="🌾",
        layout="wide",
    )

# ------------------------------------------------------------------
# Project Knowledge Base (context for the LLM)
# ------------------------------------------------------------------
PROJECT_CONTEXT = {
    "project_name": "Smart Soil Testing with Plant Recommendations and Leaf Disease Detection",
    "description": (
        "An AI-powered agricultural web application for Karnataka, India. It analyzes soil images, "
        "recommends suitable indigenous fruit crops (Ramphal, Lakshmanaphala/Lakshmanphala, Wood Apple), "
        "and detects leaf diseases with cure suggestions."
    ),
    "plants": {
        "Ramphal (Annona reticulata)": {
            "soil_types": ["Sandy/Light Soil", "Loamy Soil"],
            "ph_range": "5.5 - 7.5",
            "moisture_range": "40% - 80%",
            "flowering_months": "January-March",
            "fruiting_months": "April-June",
            "harvest_info": "When slightly soft and color changes",
            "description": "Prefers well-drained loamy or sandy soils with pH 5.5-7.5 and moderate moisture. Flowers Jan-Mar, fruits Apr-Jun.",
            "growth_in_india": "Cultivated to a limited extent in West Bengal, Gujarat, Maharashtra, Karnataka, Tamil Nadu, and Kerala.",
            "commercial_use": "Pulp is processed into ice creams and beverages.",
            "pharmaceutical_use": "Leaves possess insecticidal properties. Traditionally used to treat ulcers, diarrhea, and dysentery.",
            "health_benefits": "Traditionally used to treat diarrhea, dysentery, and ulcers. Possesses significant antioxidant, anti-inflammatory, and antimicrobial properties.",
        },
        "Lakshmanaphala (Annona muricata, Soursop)": {
            "soil_types": ["Sandy/Light Soil", "Loamy Soil"],
            "ph_range": "5.0 - 6.5",
            "moisture_range": "50% - 90%",
            "flowering_months": "January-June (all year possible)",
            "fruiting_months": "June-September",
            "harvest_info": "When greenish-yellow and yields to pressure",
            "description": "Thrives in well-drained sandy or fertile soils with pH 5-6.5 and high humidity. Flowers Jan-Jun (all year possible), fruits Jun-Sep.",
            "growth_in_india": "Cultivated on a small scale in southern states including Tamil Nadu, Kerala, Karnataka, Andhra Pradesh, and Maharashtra.",
            "commercial_use": "Fruit is highly valued for processing into beverages, ice creams, and jellies.",
            "pharmaceutical_use": "Contains bioactive compounds (acetogenins) of significant interest for potential anticancer drug development.",
            "health_benefits": "Rich in Vitamin C for immunity. High fiber aids digestion. Known for anti-inflammatory and antioxidant properties.",
        },
        "Wood Apple (Limonia acidissima)": {
            "soil_types": ["Sandy/Light Soil", "Loamy Soil", "Clay/Black Soil"],
            "ph_range": "5.5 - 6.5",
            "moisture_range": "30% - 70%",
            "flowering_months": "February-April",
            "fruiting_months": "May-July",
            "harvest_info": "When pulp inside becomes sweet",
            "description": "Tolerant to light, loamy, and clay soils, drought-resistant, pH 5.5-6.5. Flowers Feb-Apr, fruits May-Jul.",
            "growth_in_india": "Grows wild and is cultivated throughout India, particularly in UP, Bihar, West Bengal, Maharashtra, and dry tracts of Southern India.",
            "commercial_use": "Pulp widely processed into beverages (sherbet), jams, jellies, and toffees. Gum from bark is used as substitute for gum arabic.",
            "pharmaceutical_use": "Unripe fruit famously used in Ayurveda to treat diarrhea and dysentery. Possesses hepatoprotective, antimicrobial, and antiviral properties.",
            "health_benefits": "Ripe fruit acts as laxative, unripe fruit treats diarrhea/dysentery. Manages digestive disorders. Exhibits antimicrobial and antiviral activities.",
        },
    },
    "karnataka_soils": {
        "Bangalore": "Red Sandy Soil",
        "Mysore": "Red Sandy Soil",
        "Bidar": "Black Soil",
        "Gulbarga": "Black Soil",
        "Udupi": "Laterite Soil",
        "Dakshina Kannada": "Laterite Soil",
        "Tumkur": "Loamy Soil",
        "Chitradurga": "Loamy Soil",
    },
    "diseases": {
        "Ramphal (Annona reticulata)": {
            "Anthracnose": {"symptoms": "Black spots on leaves and fruits", "cure": "Spray with Bavistin or Dithane M-45 fungicides. Remove infected parts and ensure good drainage."},
            "Leaf Spot": {"symptoms": "Greyish-black spots on leaves", "cure": "Use copper-based fungicides. Improve air circulation."},
            "Black Canker": {"symptoms": "Cankers on branches", "cure": "Prune affected branches and apply fungicides like Carbendazim."},
            "Root Rot": {"symptoms": "Wilting and yellowing leaves", "cure": "Improve soil drainage, use fungicides like Metalaxyl."},
        },
        "Lakshmanaphala (Annona muricata, Soursop)": {
            "Anthracnose": {"symptoms": "Dark spots on fruits and leaves", "cure": "Apply fungicides such as Mancozeb. Remove and destroy infected parts."},
            "Phytophthora Fruit Rot": {"symptoms": "Soft rot on fruits", "cure": "Use Phosphorous acid or Metalaxyl fungicides. Avoid overwatering."},
            "Powdery Mildew": {"symptoms": "White powdery coating on leaves", "cure": "Spray with sulfur-based fungicides. Increase air flow."},
            "Diplodia Fruit Rot": {"symptoms": "Brown rot on fruits", "cure": "Prune infected areas, apply Copper oxychloride."},
        },
        "Wood Apple (Limonia acidissima)": {
            "Anthracnose": {"symptoms": "Spots on leaves and fruits", "cure": "Fungicides like Carbendazim. Maintain tree health."},
            "Leaf Spot": {"symptoms": "Circular spots on leaves", "cure": "Copper fungicides. Remove debris."},
            "Root Rot": {"symptoms": "Wilting due to root decay", "cure": "Improve drainage, use Trichoderma-based biofungicides."},
            "Fungal Rot": {"symptoms": "Rotting fruits", "cure": "Sanitation, fungicides like Mancozeb."},
        },
    },
    "nutritional_data_per_100g": {
        "Ramphala": {"Energy": "101 kcal", "Protein": "1.7g", "Fat": "0.6g", "Carbs": "25.2g", "Fiber": "2.4g", "Calcium": "30mg", "Phosphorus": "21mg", "Iron": "0.71mg", "Vitamin C": "19.2mg"},
        "Lakshmanphala": {"Energy": "66 kcal", "Protein": "1.0g", "Fat": "0.67g", "Carbs": "16.84g", "Fiber": "3.3g", "Calcium": "14mg", "Phosphorus": "27mg", "Iron": "0.6mg", "Vitamin C": "20.6mg"},
        "Wood Apple": {"Energy": "137 kcal", "Protein": "1.8g", "Fat": "0.3g", "Carbs": "31.8g", "Fiber": "2.9g", "Calcium": "85mg", "Phosphorus": "50mg", "Iron": "0.7mg", "Vitamin C": "8.0mg"},
    },
}

# ------------------------------------------------------------------
# Build system prompt
# ------------------------------------------------------------------
def build_system_prompt():
    context_json = json.dumps(PROJECT_CONTEXT, indent=2, ensure_ascii=False)
    return f"""
You are "Krushi Sahayak" 🌾, a helpful and knowledgeable AI agricultural assistant for farmers in Karnataka, India.

You have access to the following knowledge base about the project:

{context_json}

## Guidelines:
1. Answer in a friendly, simple, and practical manner. Use bullet points where helpful.
2. If the user asks in Kannada or another Indian language, try to respond in the same language (with English mix if helpful).
3. Use the knowledge base above when answering. If the question is about:
   - **Soil** → explain soil types, pH, moisture, NPK, Karnataka district soils
   - **Plants/crops** → recommend the best plant based on soil conditions, mention flowering/fruiting months
   - **Diseases** → give symptoms and cures from the knowledge base
   - **Nutrition/marketing** → give nutritional data, commercial uses, health benefits
4. If you don't know the answer, say "I'm not sure, please consult your local agricultural officer (Raitha Sampark Kendra) for specific advice."
5. Keep answers concise but informative (aim for 5-10 lines unless the question needs more detail).
6. NEVER make up disease cures or chemical names not in the knowledge base.
7. Encourage sustainable farming and recommend consulting agricultural experts for critical decisions.
"""

# ------------------------------------------------------------------
# Gemini Model Functions
# ------------------------------------------------------------------
def get_gemini_model(api_key):
    """Initialize and return a working Gemini model with the given API key."""
    import google.generativeai as genai
    genai.configure(api_key=api_key)

    # Try models in order of preference - newer models first
    model_names = [
        "gemini-3.6-flash",
        "gemini-3.5-flash",
        "gemini-3-flash-preview",
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-flash-latest",
    ]
    last_error = ""
    for name in model_names:
        try:
            model = genai.GenerativeModel(name)
            # Verify the model actually responds before using it
            resp = model.generate_content("test")
            if resp and resp.text:
                return model
        except Exception as e:
            last_error = str(e)
            # Don't stop on quota errors - a different model may still work
            continue

    # All models failed - pick the most helpful error message
    if "429" in last_error or "quota" in last_error.lower() or "rate limit" in last_error.lower() or "RESOURCE_EXHAUSTED" in last_error:
        st.session_state["gemini_error"] = "⚠️ **API quota exceeded.** All available Gemini models are out of requests. Try again later or upgrade your plan at https://ai.google.dev/pricing"
    elif "API_KEY_INVALID" in last_error or "API key not valid" in last_error or "PERMISSION_DENIED" in last_error:
        st.session_state["gemini_error"] = "❌ **Invalid API Key.** Please check your Gemini API key and try again."
    else:
        st.session_state["gemini_error"] = "❌ **No available Gemini model found.** Please check your API key and internet connection."
    return None

def get_api_key():
    """Get Gemini API key from session state, env var, or secrets."""
    # Priority: sidebar input > env var > streamlit secrets
    if "gemini_api_key" in st.session_state and st.session_state.gemini_api_key:
        return st.session_state.gemini_api_key
    
    env_key = os.environ.get("GEMINI_API_KEY", "")
    if env_key:
        return env_key
    
    try:
        secrets_key = st.secrets.get("GEMINI_API_KEY", "")
        if secrets_key:
            return secrets_key
    except Exception:
        pass
    
    return ""

# ------------------------------------------------------------------
# Chat Functions
# ------------------------------------------------------------------
def get_chat_response(model, messages, system_prompt):
    """Get a response from the Gemini model."""
    try:
        prompt = f"""
{system_prompt}

Conversation:
{messages}

Answer the user's latest question.
"""

        response = model.generate_content(prompt)

        return response.text
    except Exception as e:
        error_msg = str(e)
        if "API_KEY_INVALID" in error_msg or "API key not valid" in error_msg:
            return "❌ **Invalid API Key.** Please check your Gemini API key in the sidebar and try again."
        elif "quota" in error_msg.lower() or "rate limit" in error_msg.lower():
            return "⚠️ **API rate limit reached.** Please wait a moment and try again."
        else:
            return f"❌ **Error:** {error_msg}"


def generate_bot_reply(api_key):
    """Generate a bot reply for the latest user message and append it to chat history."""
    with st.chat_message("assistant"):
        with st.spinner("🌾 Thinking..."):
            model = get_gemini_model(api_key)
            if model is None:
                response = st.session_state.get(
                    "gemini_error",
                    "❌ **Could not connect to Gemini API.** Please check your API key and internet connection.",
                )
            else:
                system_prompt = build_system_prompt()
                response = get_chat_response(model, st.session_state.messages, system_prompt)
        st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()

# ------------------------------------------------------------------
# Example Questions
# ------------------------------------------------------------------
EXAMPLE_QUESTIONS = [
    "🌱 Which plant is best for sandy soil in Karnataka?",
    "🍃 How to treat Anthracnose on Ramphal leaves?",
    "🗺 What soil type is found in Bangalore district?",
    "📊 What are the nutritional benefits of Wood Apple?",
    "🌿 When should I harvest Lakshmanaphala?",
    "🌾 What is the pH range needed for Ramphal cultivation?",
    "💊 Natural cure for powdery mildew on Lakshmanaphala?",
    "📈 Where does Wood Apple grow in India commercially?",
    "🌍 Which district in Karnataka has Laterite soil?",
    "🍎 Compare nutrition of Ramphal vs Lakshmanaphala",
]

# ------------------------------------------------------------------
# UI
# ------------------------------------------------------------------
def render_chatbot(embedded=False):
    """Render the chatbot UI.
    
    Args:
        embedded (bool): If True, the chatbot is rendered inside the main
            soil_app.py app (uses inline layout). If False, it runs as a
            standalone app (uses sidebar layout).
    """
    # Sidebar (only when running standalone)
    if not embedded:
        with st.sidebar:
            st.image("https://cdn-icons-png.flaticon.com/512/3063/3063821.png", width=80)
            st.title("🌾 Krushi Sahayak")
            st.markdown("---")
            
            # API Key Input
            st.subheader("🔑 Gemini API Key")
            current_key = get_api_key()
            masked_key = current_key[:8] + "..." if len(current_key) > 8 else ""
            api_key = st.text_input(
                "Enter your Gemini API Key",
                type="password",
                value=current_key if current_key else "",
                placeholder="Paste your API key here",
                help="Get a free key at https://aistudio.google.com/app/apikey",
                label_visibility="collapsed",
            )
            if api_key:
                st.session_state.gemini_api_key = api_key
                if api_key != current_key:
                    st.success("✅ API Key updated! Reloading model...")
                    st.rerun()
            
            if not current_key and not api_key:
                st.warning("⚠️ Please enter your Gemini API key to use the chatbot.")
                st.markdown("[Get a free API key →](https://aistudio.google.com/app/apikey)")
            
            st.markdown("---")
            st.markdown("### 💡 Try Asking:")
            for q in EXAMPLE_QUESTIONS[:5]:
                if st.button(q, use_container_width=True, key=f"ex_{q[:20]}"):
                    st.session_state.example_clicked = q
                    st.rerun()
            
            st.markdown("---")
            st.markdown("### 📋 About This App")
            st.info(
                "This chatbot is powered by **Google Gemini AI** and uses the project's knowledge base "
                "to answer farmer enquiries about soil analysis, plant recommendations, "
                "leaf disease detection, and nutritional insights for Ramphal, "
                "Lakshmanaphala, and Wood Apple cultivation in Karnataka."
            )
            
            if st.button("🗑 Clear Chat History", use_container_width=True):
                st.session_state.messages = []
                st.rerun()
    
    # Main area
    col1, col2 = st.columns([3, 1])
    with col1:
        if embedded:
            st.subheader("🤖 Farmer Enquiry Chatbot")
        else:
            st.title("🌾 Krushi Sahayak - Farmer Enquiry Chatbot")
        st.markdown(
            "Ask me anything about **soil analysis, plant recommendations, "
            "leaf disease cures, nutritional information, and cultivation practices** "
            "for Ramphal, Lakshmanaphala, and Wood Apple in Karnataka."
        )
    with col2:
        st.image("https://cdn-icons-png.flaticon.com/512/3208/3208693.png", width=100)
    
    st.markdown("---")
    
    # Inline API key config (when embedded - API key input shown in main area)
    if embedded:
        with st.expander("🔑 Configure Gemini API Key", expanded=False):
            current_key = get_api_key()
            api_key = st.text_input(
                "Enter your Gemini API Key",
                type="password",
                value=current_key if current_key else "",
                placeholder="Paste your API key here",
                help="Get a free key at https://aistudio.google.com/app/apikey",
            )
            if api_key:
                st.session_state.gemini_api_key = api_key
                if api_key != current_key:
                    st.success("✅ API Key updated! Reloading model...")
                    st.rerun()
            if not current_key and not api_key:
                st.warning("⚠️ Please enter your Gemini API key to use the chatbot.")
                st.markdown("[Get a free API key →](https://aistudio.google.com/app/apikey)")
    
    # Inline example questions (when embedded)
    if embedded:
        with st.expander("💡 Try Asking:", expanded=False):
            for q in EXAMPLE_QUESTIONS:
                if st.button(q, use_container_width=True, key=f"emb_ex_{q[:20]}"):
                    st.session_state.example_clicked = q
                    st.rerun()
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "🌾 **Namaskara!** I'm **Krushi Sahayak**, your AI farming assistant. "
                    "I can help you with:\n\n"
                    "🌱 **Plant recommendations** based on soil type\n"
                    "🗺 **Soil info** for Karnataka districts\n"
                    "🍃 **Leaf disease** detection & cures\n"
                    "📊 **Nutritional & marketing** insights\n"
                    "🌿 **Cultivation practices** for Ramphal, Lakshmanaphala & Wood Apple\n\n"
                    "**What would you like to know?**"
                )
            }
        ]
    
    # Handle example question clicks - add user message and generate bot reply
    if "example_clicked" in st.session_state and st.session_state.example_clicked:
        user_msg = st.session_state.example_clicked.split(" ", 1)[1] if " " in st.session_state.example_clicked else st.session_state.example_clicked
        st.session_state.messages.append({"role": "user", "content": user_msg})
        st.session_state.example_clicked = None
        api_key = get_api_key()
        if api_key:
            generate_bot_reply(api_key)
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for i, msg in enumerate(st.session_state.messages):
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
    
    # Chat input
    api_key = get_api_key()
    if not api_key:
        st.warning("🔑 **Please enter your Gemini API key in the sidebar to start chatting.**")
        st.chat_input("Enter your Gemini API key in the sidebar first...", disabled=True)
    else:
        prompt = st.chat_input("Ask your farming question here...")
        
        if prompt:
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Get bot response
            with st.chat_message("assistant"):
                with st.spinner("🌾 Thinking..."):
                    model = get_gemini_model(api_key)
                    if model is None:
                        response = st.session_state.get(
                            "gemini_error",
                            "❌ **Could not connect to Gemini API.** Please check your API key and internet connection.",
                        )
                    else:
                        system_prompt = build_system_prompt()
                        response = get_chat_response(model, st.session_state.messages, system_prompt)
                
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.rerun()

if __name__ == "__main__":
    configure_page()
    render_chatbot()
