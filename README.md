# NYAYA-AI: Bangladesh Legal Information & Advisory Expert System

**Topic:** Knowledge Representation and Knowledge-Based Reasoning (Artificial Intelligence Lab)

An educational AI Expert System focused on **Bangladesh's Consumer Rights Protection Act, 2009 (CRPA)** and the **Directorate of National Consumer Rights Protection (DNCRP)**.

## Features & AI Concepts
- **Knowledge Representation:** Predicate Logic (`PurchasedProduct(Customer, Product)`), First-Order Logic (`∀x`), IF-THEN Production Rules, and Semantic Networks.
- **Custom Inference Engine (`inference_engine.py`):**
  - **Forward Chaining** (Data-driven: Facts → Conclusions)
  - **Backward Chaining** (Goal-driven: Goal → Proof Tree)
  - **Exception Handling** (Detects expired warranties, commercial resale, or >30-day filing window)
  - **Explanation Facility** (Step-by-step rule activation trace & legal citations)
- **SQLite Knowledge Base (`database.py`):** Dynamic storage of rules, concepts, semantic relations, user profiles, and case assessments.
- **Interactive Knowledge Graph (`knowledge_graph.py`):** NetworkX + Plotly cyber-legal semantic network + Matplotlib high-DPI PNG export.
- **12 Streamlit Modules (`app.py`):** Dashboard, User Profile, Legal Problem Assessment, Legal Analysis, Forward Chaining, Backward Chaining, Knowledge Base, Knowledge Graph, Explanation System, Legal Information Library, Admin Panel, and About Project.

## Quick Start
```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

## Disclaimer
This is an educational legal information system, not a substitute for professional legal advice.
