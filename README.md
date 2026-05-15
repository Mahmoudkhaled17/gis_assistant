# 🌍 Smart GIS Assistant Pro

An AI-powered web application built for GIS engineers to automate scripting, analyze imagery, and parse complex spatial data.

## 🚀 Features
- **Multi-Model Support:** Choose between Gemini 2.0, Claude 3.5, and Llama 3.3 via OpenRouter.
- **Vision Integration:** Upload satellite images and chat with the AI about them.
- **Specialized Personas:**
  - **QGIS Expert:** Generates modern PyQGIS scripts.
  - **Remote Sensing Analyst:** Technical imagery analysis and EPSG citation.
  - **Address Parser:** Handles messy Egyptian/International addresses.
  - **Spatial Analyst:** Explains complex spatial statistics.
- **Interactive UI:** Built with Streamlit, featuring streaming responses and chat history.
- **Security:** API keys are handled via secure input or `.env` files.

## 🛠️ Setup Instructions

1. **Clone the repository:**
   ```bash
   cd Desktop/gis_assistant
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Key:**
   - Create a `.env` file based on `.env.example`.
   - OR enter your key directly in the application sidebar.

4. **Run the application:**
   ```bash
   streamlit run app.py
   ```

## 📦 Project Structure
- `app.py`: Main Streamlit application code.
- `requirements.txt`: Python dependencies.
- `DESIGN.md`: Detailed design justification and test cases (for grading).
- `.env.example`: Template for environment variables.
- `images/`: Directory for sample images.

## 🎓 Academic Info
- **Course:** ITI GenAI Course - GIS Track
- **Assignment:** Day 3 Lab - AI-Powered GIS Assistant
- **Student:** Mahmoud
