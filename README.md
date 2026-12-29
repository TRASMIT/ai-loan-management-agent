# AI-Powered Loan Management and Document Review System

An AI-assisted loan management system that combines financial assessment, machine learning, document processing, and generative AI to support loan officers in reviewing loan applications.

## Overview

This project provides a structured workflow for evaluating loan applications and reviewing supporting financial documents.

It combines deterministic financial calculations, machine learning predictions, PDF information extraction, document validation, and a Gemini-powered AI analysis agent.

**Important:** This is a decision-support system. It does not autonomously approve or reject loan applications. Final decisions must be made by an authorized human loan officer.

## Key Features

- **Loan application management:** Store and retrieve customer loan applications.
- **Financial assessment:** Calculate disposable income, proposed EMI, total monthly debt, and debt-to-income ratio (DTI).
- **Machine learning:** Generate advisory loan-risk predictions using trained ML models.
- **Document classification:** Classify uploaded documents, including salary slips and bank statements.
- **PDF processing:** Extract text and relevant financial information from uploaded documents.
- **Salary slip validation:** Extract applicant name, basic salary, gross salary, net salary, and employer.
- **Discrepancy detection:** Compare extracted salary information with loan application details.
- **Document review dashboard:** Display extracted information, missing fields, validation results, and discrepancies.
- **AI analysis agent:** Use LangGraph to orchestrate application retrieval, financial assessment, document analysis, and Gemini-generated summaries.
- **Synthetic document detection:** Identify known indicators of demonstration or synthetic documents.
- **Role-based authentication:** Protect loan officer functionality.
- **Human-in-the-loop review:** Require human review before final loan decisions.

## Technology Stack

| Component | Technologies |
|---|---|
| Programming language | Python |
| Backend API | FastAPI |
| Dashboard | Streamlit |
| Database | SQLite |
| Machine Learning | Scikit-learn |
| Generative AI | Google Gemini API |
| Agent orchestration | LangGraph |
| PDF processing | PyMuPDF and OCR tools |
| Authentication | JWT-based authentication |
| Testing | Pytest |
| Model storage | Joblib |

## Project Architecture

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

## Application Workflow

1. A customer loan application is retrieved.
2. The financial assessment module calculates affordability metrics.
3. Uploaded supporting documents are processed and classified.
4. Relevant financial information is extracted from the documents.
5. Validation and discrepancy checks are performed.
6. The AI agent compiles the results and generates an explanatory summary.
7. The loan officer reviews the evidence and makes the final decision.

## Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd loan-management-ai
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
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secure_secret_key
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Never commit your actual `.env` file or API keys.

## Running the Application

### Start the FastAPI backend

```bash
python -m uvicorn app.api:app --reload
```

API documentation:

`http://127.0.0.1:8000/docs`

### Start the Streamlit dashboard

Open a second terminal, activate the virtual environment, and run:

```bash
python -m streamlit run dashboard/officer_dashboard.py
```

## Running Tests

Execute the automated test suite:

```bash
python -m pytest -v
```

**Latest verified result:** 64 tests passed.

## Security and Limitations

- Loan officer functionality is protected through role-based authentication.
- Passwords are hashed before storage.
- API credentials and environment secrets must remain outside version control.
- ML predictions and Gemini-generated explanations are advisory, not authoritative.
- Extracted document information may contain OCR errors and requires appropriate verification.
- Synthetic test documents must not be treated as genuine financial evidence.
- This project is an educational decision-support prototype, not a production-ready lending or credit-underwriting platform.

## Future Improvements

- Improved OCR accuracy and confidence-aware extraction.
- More comprehensive bank statement analysis.
- Retrieval-Augmented Generation (RAG) for policy and document-based assistance.
- Enhanced model evaluation and explainability.
- Docker-based deployment and cloud hosting.