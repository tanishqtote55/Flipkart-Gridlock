# Traffic AI: Predictive Parking Enforcement Dashboard

## 1. Title
**Traffic AI: Predictive Parking Enforcement Dashboard**

## 2. Description
An end-to-end, AI-driven traffic intelligence platform designed to transition parking enforcement from reactive to predictive. The application ingests and processes large-scale, anonymized police violation datasets (comprising spatial, temporal, and violation-type data). 

**Key Features:**
- **Dynamic Hotspot Extraction:** Utilizes spatial binning (≈110-meter resolution) to identify major violation zones without computationally heavy clustering, making it extremely fast.
- **AI Damage Score Engine:** Computes a unique severity score (`Violation Count × Location Vulnerability Factor`) by penalizing junctions that exhibit dangerous late-night patterns (Midnight to 6 AM).
- **Predictive Dispatch Intelligence:** Analyzes historical hourly profiles and day-of-week trends to forecast the most severe upcoming violation spikes for the next 24 hours, recommending actionable patrol dispatches.
- **Live Geospatial Dashboard:** A sleek, light-themed interactive map with dynamic markers, backed by urgency leaderboards and Danger Window time-series charts.

## 3. Demo Link & Deployment Strategy
*(Replace this section with your actual link once deployed)*
**Live Demo:** `[Insert Deployment URL Here]`

**Recommended Free Deployment Options for Submission:**
1. **Streamlit Community Cloud (Easiest):** 
   - Push your code to a public GitHub repository.
   - Go to [share.streamlit.io](https://share.streamlit.io), connect your GitHub, and select `app.py`. It deploys automatically for free.
2. **HuggingFace Spaces:**
   - Create a free account on HuggingFace and create a new Space.
   - Select the "Streamlit" SDK, upload your files (`app.py`, `jan to may police violation...csv`, and a `requirements.txt`), and it hosts it instantly.
3. **Render:**
   - Great for standard web-service hosting. Requires adding a `requirements.txt` and setting the start command to `streamlit run app.py --server.port $PORT`.

## 4. Instructions to Run (Local Environment)

### Prerequisites
- Python 3.13 installed.

### Setup Instructions
1. **Open your terminal** and navigate to the project directory.
2. **Create a virtual environment:**
   ```bash
   python -m venv env
   ```
3. **Activate the virtual environment:**
   - On Windows:
     ```bash
     .\env\Scripts\activate
     ```
   - On Mac/Linux:
     ```bash
     source env/bin/activate
     ```
4. **Install the required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application
Once dependencies are installed, start the local server by running:
```bash
streamlit run app.py
```
The dashboard will automatically open in your default web browser at `http://localhost:8501`.
