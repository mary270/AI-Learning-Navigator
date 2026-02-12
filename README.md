# 🧠 The Adaptive Learning Path Generator with Real-Time Knowledge Graph

An intelligent AI-powered system that creates personalized, dynamic learning roadmaps for any technical domain. This project uses Gemini AI to craft expert learning paths and adaptive assessments to track student mastery.

## 🚀 Key Features (System Requirements Met)

### 1. 📝 Assess Current Knowledge
- **Expert Challenge Mode**: Generates 10 extremely tough, unique multiple-choice questions per topic to test deep conceptual understanding.
- **Adaptive Scoring**: The backend tracks mastery levels. Correct answers increase mastery (+20%), while incorrect answers have a slight penalty (-10%), simulating an adaptive difficulty curve.

### 2. 🧠 Build a Knowledge Graph
- **Dynamic Visualization**: Uses a sophisticated **Spring Layout** (powered by NetworkX) to visualize prerequisites and dependencies between concepts without overlap.
- **Status Indicators**: Nodes change color from **Blue (To Do)** to **Green (Mastered)** in real-time as you progress.

### 3. 📋 Custom Learning Path
- **Personalized Roadmap**: Generates a day-by-day study plan with high-quality resources (documentation, videos, or courses) for every topic in your chosen domain.

### 4. 🔄 Track & Adapt
- **Real-Time Reorganization**: As you mark topics as "Completed" or pass challenges, the learning path dynamically updates to reflect your most urgent next steps.
- **State Management**: Your progress is synchronized between the backend and frontend for a seamless experience.

### 5. 📊 Predict Success
- **Confidence Scoring**: Shows a live **Mastery Score** in the sidebar.
- **Success Analytics**: Predicts your likelihood of passing a final assessment and highlights specifically which topics are "Focus Areas" (weak points).

---

## 🛠️ Technical Stack
- **Backend**: FastAPI (Python 3.8+)
- **Frontend**: Streamlit (Premium UI with Custom CSS)
- **AI Engine**: Gemini 1.5 Flash (Direct REST API integration for maximum compatibility)
- **Visualization**: Matplotlib & NetworkX

---

## 🚀 Deployment Instructions

### 1. Connect to GitHub
- Create a new repository on [GitHub](https://github.com/new).
- Upload all project files (except `venv`) to the repository.

### 2. Deploy to Streamlit Cloud
- Go to [Streamlit Cloud](https://share.streamlit.io/).
- Click **"New App"** and select your GitHub repository.
- Set the Main file path to: `app.py`.
- Click **"Deploy"**.

### 3. Running Locally
```powershell
pip install -r requirements.txt
streamlit run app.py
```

---

## 🛡️ Reliability & Fallback
The system includes a **Hybrid AI Logic**:
- If the AI API is restricted or failing, the system automatically provides high-quality **Local Fallback Roadmaps** for popular topics (Web Dev, Machine Learning, etc.).
- Includes a **Generic Fallback Generator** to ensure the app works for *any* topic you enter, regardless of connectivity issues.

---
*Created with ❤️ for Advanced AI Learning.*
