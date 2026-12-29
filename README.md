# AI-Powered Loan Management and Document Review System

An AI-assisted loan management system combining financial assessment, machine learning, document processing and generative AI to support loan officers in reviewing loan applications.

## Overview

This project provides an integrated workflow for evaluating loan applications and reviewing supporting financial documents.

It combines deterministic financial calculations, machine learning predictions, PDF information extraction, document validation and a Gemini-powered AI analysis agent orchestrated using LangGraph.

**Important:** This is a human-in-the-loop decision-support system. It does not autonomously approve or reject loan applications. Final decisions must be made by an authorized loan officer.

## Key Features

- **Loan Application Management:** Retrieve and manage customer loan applications.
- **Financial Assessment:** Calculate disposable income, proposed EMI, total monthly debt and debt-to-income (DTI) ratio.
- **Machine Learning:** Generate advisory loan-risk predictions using Scikit-learn models.
- **Document Classification:** Classify uploaded documents, including salary slips and bank statements.
- **PDF Information Extraction:** Extract relevant financial information from uploaded documents.
- **Salary Slip Validation:** Extract applicant name, basic salary, gross salary, net salary and employer.
- **Discrepancy Detection:** Compare extracted salary information against loan application details.
- **Document Review Dashboard:** Display extracted information, missing fields, validation results and discrepancies.
- **AI Analysis Agent:** Use LangGraph to orchestrate application retrieval, financial assessment, document analysis and Gemini-generated summaries.
- **Synthetic Document Detection:** Identify known indicators of demonstration or synthetic documents.
- **Role-Based Authentication:** Protect loan officer functionality.
- **Human-in-the-Loop Review:** Require human review before final loan decisions.

## Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python |
| Backend API | FastAPI |
| Dashboard | Streamlit |
| Database | SQLite |
| Machine Learning | Scikit-learn |
| Generative AI | Google Gemini API |
| Agent Orchestration | LangGraph |
| PDF Processing | PyMuPDF and OCR tools |
| Authentication | JWT |
| Testing | Pytest |
| Model Storage | Joblib |

## System Architecture

```mermaid
flowchart TD
    A[Loan Application] --> B[FastAPI Backend]
    B --> C[Application Retrieval]
    C --> D[Financial Assessment]
    D --> E[Document Processing]
    E --> F[Document Classification]
    F --> G[PDF Information Extraction]
    G --> H[Validation and Discrepancy Detection]
    H --> I[LangGraph AI Agent]
    I --> J[Gemini AI Analysis]
    D --> I
    I --> K[Final Analysis Summary]
    K --> L[Streamlit Loan Officer Dashboard]
    L --> M[Human Loan Officer Review]
```

## Application Workflow

1. Retrieve the customer's loan application.
2. Calculate financial affordability metrics.
3. Process and classify uploaded supporting documents.
4. Extract relevant financial information from documents.
5. Perform validation and discrepancy checks.
6. Orchestrate the workflow using LangGraph.
7. Generate an explanatory analysis using Gemini.
8. Present the results to the loan officer for human review.

## Project Structure

```text
loan-management-ai/
│
├── app/
│   ├── agent/
│   │   ├── llm_client.py
│   │   ├── nodes.py
│   │   ├── run_agent.py
│   │   ├── state.py
│   │   └── workflow.py
│   │
│   ├── core/
│   ├── database/
│   ├── document_processing/
│   ├── models/
│   ├── services/
│   └── api.py
│
├── dashboard/
│   └── officer_dashboard.py
│
├── data/
├── ml/
│   └── artifacts/
│
├── scripts/
├── tests/
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/TRASMIT/ai-loan-management-agent.git
cd ai-loan-management-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secure_secret_key
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace the placeholders with your own values.

Never commit your actual `.env` file, API keys or other credentials to GitHub.

### 5. Start the application

Start the FastAPI backend:

```bash
python -m uvicorn app.api:app --reload
```

FastAPI API documentation:

http://127.0.0.1:8000/docs

Open a second terminal, activate the virtual environment and start the Streamlit dashboard:

```bash
python -m streamlit run dashboard/officer_dashboard.py
```

## Running Tests

Run the automated test suite:

```bash
python -m pytest -v
```

**Latest verified result: 64 tests passed.**

## Security and Limitations

- Loan officer functionality is protected through role-based authentication.
- Passwords are hashed before storage.
- Environment secrets and API credentials must remain outside version control.
- Machine learning predictions and Gemini-generated explanations are advisory, not authoritative.
- Extracted document information may contain OCR errors and requires appropriate verification.
- Synthetic test documents must not be treated as genuine financial evidence.
- Final loan decisions require authorized human review.
- This project is an educational decision-support prototype, not a production-ready lending or credit-underwriting platform.

## Future Improvements

- Improved OCR accuracy and confidence-aware extraction.
- More comprehensive bank statement analysis.
- Retrieval-Augmented Generation (RAG) for policy and document-based assistance.
- Enhanced machine learning evaluation and explainability.
- Docker-based deployment and cloud hosting.

## Author

**TRASMIT**

GitHub: https://github.com/TRASMIT