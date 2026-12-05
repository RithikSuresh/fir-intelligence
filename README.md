<<<<<<< HEAD
🚓 FIR Intelligence AssistantTransforming unstructured police FIR narratives into structured, actionable, cross-linked crime intelligence.👥 Team InformationDetailsInformationTeam NameOblivionXTrackAITeam LeadJash BhalaraTeam MemberRithik Suresh🎯 Problem StatementFirst Information Report (FIR) databases contain extensive amounts of critical investigative data. However, FIR narratives are largely unstructured, making large-scale analysis difficult and inefficient:Manual Effort: Investigators must manually review dozens of FIRs to identify recurring modus operandi (MO), suspect profiles, or geographic overlap.Siloed Insights: Cross-FIR pattern discovery across different districts or timeframes is exceptionally time-consuming.Delayed Action: Critical connections between seemingly unrelated crimes often go undetected during early investigation stages.💡 SolutionWe developed an AI-powered FIR Intelligence Prototype powered by IBM Bob.The system digests unstructured FIR narratives, extracts key entities into structured data formats, runs cross-FIR similarity matching to spot hidden crime networks, and visualizes connections through a feature-rich, interactive Streamlit dashboard.┌──────────────┐     ┌───────────────┐     ┌────────────────────────┐
│  JSON FIR    │ ──> │   IBM Bob     │ ──> │ Structured Intelligence│
│  Upload      │     │  AI Engine    │     │      Extraction        │
└──────────────┘     └───────────────┘     └───────────┬────────────┘
                                                       │
┌──────────────┐     ┌───────────────┐                 │
│ Downloadable │ <── │  Streamlit    │ <───────────────┘
│ CSV/JSON     │     │  Dashboard &  │     ┌────────────────────────┐
│ Reports      │     │ Cluster Graph │ <── │ Cross-FIR Matching &   │
└──────────────┘     └───────────────┘     │ Connection Detection   │
                                           └────────────────────────┘
✨ Key Features📄 JSON FIR Upload & Auto-Processing: Ingest raw FIR files instantly into the pipeline.🧠 IBM Bob Intelligence Extraction: Automatically extracts key investigative fields (crime type, MO, accused details, location, victim profile, evidence).🔗 Cross-FIR Matching Engine: Compares entities across cases to link related crimes and highlight potential repeat offenders or crime rings.🌐 Cluster & Network Detection: Groups related FIRs together based on shared attributes and geographic patterns.📊 Interactive Analytics Dashboard: Explore live insights with Plotly charts and export structured reports as JSON/CSV.🛠️ Tech StackLanguage: PythonDashboard Framework: StreamlitAI Engine: IBM BobData Processing: Pandas, JSONVisualization: PlotlyVersion Control: Git / GitHub🚀 Quick Start & InstallationFor full deployment notes, refer to docs/setup-guide.md.Bash# 1. Clone the repository
git clone https://github.com/YourUsername/YourRepoName.git
cd YourRepoName

# 2. Create and activate virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the application
streamlit run app.py
🎥 Demo & Media🎬 Demo Video: [Watch Video Demo](Add your video link here)🌐 Live Application: [Access Live Prototype](Add your deployed application link if available)ScreenshotsFIR Upload & AI ExtractionCross-FIR Matching & ClustersInteractive DashboardAdd ScreenshotAdd ScreenshotAdd Screenshot🏆 What We're Most Proud OfOur key highlight is delivering a complete, end-to-end FIR intelligence pipeline:$$\text{Upload} \longrightarrow \text{IBM Bob Analysis} \longrightarrow \text{Structured Extraction} \longrightarrow \text{Cross Matching} \longrightarrow \text{Cluster Detection} \longrightarrow \text{Interactive Dashboard} \longrightarrow \text{Export}$$This prototype showcases how raw, messy legal text can be reliably converted into actionable intelligence while ensuring human law enforcement officers remain firmly in the loop to validate high-value leads.⚠️ Known LimitationsInput Formats: Current MVP supports JSON formatted input; direct parsing of PDF, DOCX, or scanned physical FIRs is not yet integrated.Human-in-the-Loop: AI-generated extractions and match scores require validation by qualified investigators.False Positives: Probability-based matching may occasionally suggest coincidental linkages.Production Integration: Prototype operates standalone and is not yet connected to official police database infrastructures (e.g., CCTNS).
=======
# Fir-intelligence-Bob-ai-hackathon
>>>>>>> ac5c190193b651c2ada3db22fc26e61a69100612
