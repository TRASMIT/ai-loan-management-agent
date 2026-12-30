from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
import sqlite3
import psycopg

from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    UploadFile,
    File,
    status
)

from app.models.loan import (
    LoanApplication,
    LoanApplicationUpdate,
    StatusUpdateRequest,
    DocumentReviewUpdateRequest
)

from app.models.auth import (
    UserRegisterRequest,
    UserLoginRequest
)

from app.models.risk import RiskPredictionRequest

from app.database.db import (
    get_application_by_customer_id,
    update_application,
    delete_application,
    get_pending_document_reviews_db,
    update_document_review_db,
    get_ml_prediction_history_db,
    create_table,
    migrate_database,
    create_users_table,
    create_status_history_table,
    create_document_reviews_table,
    create_ml_prediction_history_table
)

from app.services.loan_service import (
    create_application_service,
    get_all_applications_service,
    get_application_service,
    assess_application_service,
    assess_customer_application_service,
    get_customer_application_service,
    change_application_status_service,
    get_application_status_service,
    get_application_history_service,
    get_customer_application_status_service,
    get_customer_application_history_service
)

from app.services.auth_service import (
    register_user_service,
    login_user_service
)

from app.core.dependencies import (
    get_current_user,
    require_role
)

from app.services.risk_service import (
    predict_loan_risk,
    save_prediction_history
)

from app.services.document_service import (
    analyze_loan_document,
    analyze_document_for_application
)

from app.agent.run_agent import run_agent

from fastapi.security import OAuth2PasswordRequestForm

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:

    # 1. Create the main loan applications table
    create_table()

    # 2. Add missing columns to existing databases
    migrate_database()

    # 3. Create user authentication table
    create_users_table()

    # 4. Create application status history
    create_status_history_table()

    # 5. Create document review table
    create_document_reviews_table()

    # 6. Create ML prediction history table
    create_ml_prediction_history_table()

    yield
app = FastAPI(
    title="Loan Management AI",
    description="Backend API for the AI-powered Loan Management System",
    version="1.0.0",
    lifespan=lifespan
)
# --------------------------------------------------
# 1. BASIC ENDPOINTS
# --------------------------------------------------


@app.get("/")
def home():
    return {
        "message": "Loan Management AI API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/test/{customer_id}")
def test_customer(customer_id: str):

    if customer_id == "C001":
        return {
            "customer_id": "C001",
            "name": "Rahul"
        }

    raise HTTPException(
        status_code=404,
        detail="Customer not found"
    )


@app.get("/filter")
def filter_applications(min_income: float = 20000):

    return {
        "minimum_income": min_income
    }


# --------------------------------------------------
# 2. CREATE AND READ LOAN APPLICATIONS
# --------------------------------------------------

@app.post(
    "/applications",
    status_code=status.HTTP_201_CREATED
)
def create_application(
    application: LoanApplication,
    current_user: dict = Depends(
        require_role("CUSTOMER")
    )
):
    try:
        return create_application_service(
            application.model_dump(),
            owner_user_id=current_user["user_id"]
        )

    except (sqlite3.IntegrityError, psycopg.IntegrityError):
        raise HTTPException(
            status_code=409,
            detail="Customer ID already exists"
        )


@app.get("/applications")
def get_applications(
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):
    return get_all_applications_service()


@app.get("/applications/{customer_id}")
def get_application(
    customer_id: str,
    current_user: dict = Depends(get_current_user)
):

    if current_user["role"] == "LOAN_OFFICER":
        application = get_application_service(customer_id)

    else:
        application = get_customer_application_service(
            customer_id,
            current_user["user_id"]
        )

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    return application


# --------------------------------------------------
# 3. UPDATE LOAN APPLICATION - PATCH
# --------------------------------------------------

@app.patch("/applications/{customer_id}")
def patch_application(
    customer_id: str,
    updates: LoanApplicationUpdate,
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    existing = get_application_by_customer_id(customer_id)

    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Loan application not found"
        )

    current_data = {
        "customer_id": existing["customer_id"],
        "name": existing["name"],
        "age": existing["age"],
        "monthly_income": existing["income"],
        "monthly_expenses": existing["expenses"],
        "existing_emi": existing["existing_emi"],
        "loan_amount": existing["loan_amount"],
        "loan_tenure_months": existing["loan_tenure_months"],
        "annual_interest_rate": existing["annual_interest_rate"]
    }

    changes = updates.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not changes:
        raise HTTPException(
            status_code=400,
            detail="No valid fields provided for update"
        )

    updated_data = {
        **current_data,
        **changes
    }

    try:
        validated = LoanApplication(**updated_data)

        rows_updated = update_application(
            customer_id,
            changes
        )

        return {
            "message": "Application updated successfully",
            "rows_updated": rows_updated,
            "application": validated.model_dump()
        }

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


# --------------------------------------------------
# 4. REPLACE LOAN APPLICATION - PUT
# --------------------------------------------------

@app.put("/applications/{customer_id}")
def replace_application(
    customer_id: str,
    applicant: LoanApplication,
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    if applicant.customer_id != customer_id:
        raise HTTPException(
            status_code=400,
            detail="Customer ID in URL and body must match"
        )

    existing = get_application_by_customer_id(customer_id)

    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Loan application not found"
        )

    data = applicant.model_dump(
        exclude={"customer_id"}
    )

    rows_updated = update_application(
        customer_id,
        data
    )

    return {
        "message": "Application replaced successfully",
        "rows_updated": rows_updated,
        "application": applicant.model_dump()
    }


# --------------------------------------------------
# 5. DELETE LOAN APPLICATION
# --------------------------------------------------

@app.delete(
    "/applications/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_application(
    customer_id: str,
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    deleted = delete_application(customer_id)

    if deleted == 0:
        raise HTTPException(
            status_code=404,
            detail="Loan application not found"
        )

    return None


# --------------------------------------------------
# 6. LOAN AFFORDABILITY ASSESSMENT
# --------------------------------------------------

@app.get("/applications/{customer_id}/assessment")
def assess_application(
    customer_id: str,
    current_user: dict = Depends(get_current_user)
):

    if current_user["role"] == "LOAN_OFFICER":
        result = assess_application_service(customer_id)

    else:
        result = assess_customer_application_service(
            customer_id,
            current_user["user_id"]
        )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    return result


# --------------------------------------------------
# 7. CHANGE APPLICATION STATUS
# --------------------------------------------------

@app.patch("/applications/{customer_id}/status")
def change_application_status(
    customer_id: str,
    request: StatusUpdateRequest,
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    try:
        result = change_application_status_service(
            customer_id=customer_id,
            new_status=request.new_status,
            changed_by=current_user["user_id"],
            reason=request.reason
        )

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Application not found"
            )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


# --------------------------------------------------
# 8. GET APPLICATION STATUS
# --------------------------------------------------

@app.get("/applications/{customer_id}/status")
def get_application_status(
    customer_id: str,
    current_user: dict = Depends(get_current_user)
):

    if current_user["role"] == "LOAN_OFFICER":
        result = get_application_status_service(customer_id)

    else:
        result = get_customer_application_status_service(
            customer_id,
            current_user["user_id"]
        )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    return result


# --------------------------------------------------
# 9. GET APPLICATION STATUS HISTORY
# --------------------------------------------------

@app.get("/applications/{customer_id}/history")
def get_status_history(
    customer_id: str,
    current_user: dict = Depends(get_current_user)
):

    if current_user["role"] == "LOAN_OFFICER":
        result = get_application_history_service(customer_id)

    else:
        result = get_customer_application_history_service(
            customer_id,
            current_user["user_id"]
        )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    return result


# --------------------------------------------------
# 10. USER REGISTRATION
# Public registration creates CUSTOMER accounts only.
# --------------------------------------------------

@app.post("/auth/register")
def register_user(request: UserRegisterRequest):

    try:
        user = register_user_service(
            request.model_dump()
        )

        return {
            "message": "Registration successful",
            "user": user
        }

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


# --------------------------------------------------
# 11. USER LOGIN
# --------------------------------------------------

@app.post("/auth/login")
def login(request: OAuth2PasswordRequestForm = Depends()):
    result = login_user_service(
        request.username,
        request.password
    )

    if result is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    return result

# --------------------------------------------------
# 12. CURRENT USER PROFILE
# --------------------------------------------------

@app.get("/auth/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user)
):

    return {
        "user_id": current_user["user_id"],
        "username": current_user["username"],
        "role": current_user["role"]
    }


# --------------------------------------------------
# 13. LOAN OFFICER DASHBOARD
# --------------------------------------------------

@app.get("/officer/dashboard")
def officer_dashboard(
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    return {
        "message": "Welcome to the loan officer dashboard",
        "officer": current_user["username"]
    }


# --------------------------------------------------
# 14. ML RISK PREDICTION
# --------------------------------------------------

@app.post("/risk/predict")
def predict_risk(
    application: RiskPredictionRequest,
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    try:
        existing_application = get_application_by_customer_id(
            application.customer_id
        )

        if existing_application is None:
            raise HTTPException(
                status_code=404,
                detail="Loan application not found"
            )

        result = predict_loan_risk(application)

        input_data = application.model_dump()

        prediction_id = save_prediction_history(
            customer_id=application.customer_id,
            officer_id=current_user["user_id"],
            input_data=input_data,
            result=result
        )

        return {
            "message": "Risk prediction generated and saved",
            "prediction_id": prediction_id,
            "customer_id": application.customer_id,
            "result": result
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="Risk model is not available"
        )


# --------------------------------------------------
# 15. GENERAL DOCUMENT ANALYSIS
# --------------------------------------------------

@app.post("/documents/analyze")
async def analyze_document_endpoint(
    file: UploadFile = File(...),
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    try:
        result = await analyze_loan_document(
            uploaded_file=file,
            customer_id="DOCUMENT_REVIEW"
        )

        return {
            "message": "Document analysis completed",
            "result": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document processing failed"
        )

    finally:
        await file.close()


# --------------------------------------------------
# 16. DOCUMENT ANALYSIS FOR AN APPLICATION
# --------------------------------------------------

@app.post("/applications/{customer_id}/documents/analyze")
async def analyze_application_document(
    customer_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    try:
        application = get_application_by_customer_id(customer_id)

        if application is None:
            raise HTTPException(
                status_code=404,
                detail="Loan application not found"
            )

        result = await analyze_document_for_application(
            uploaded_file=file,
            application=application
        )

        return {
            "message": "Application document analysis completed",
            "customer_id": customer_id,
            "result": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document analysis failed"
        )

    finally:
        await file.close()

# --------------------------------------------------
# 17. AI AGENT DOCUMENT ANALYSIS
# --------------------------------------------------

@app.post("/applications/{customer_id}/agent/analyze")
async def analyze_application_with_agent(
    customer_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    try:
        result = await run_agent(
            customer_id=customer_id,
            uploaded_file=file
        )

        return {
            "message": "AI agent analysis completed",
            "customer_id": customer_id,

            "summary": result.get("final_summary"),

            "financial_assessment": result.get(
                "financial_assessment"
            ),

            "document_results": result.get(
                "document_results"
            ),

            "issues": result.get("issues", []),

            "human_review_required": result.get(
                "human_review_required", True
            )
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="AI agent analysis failed"
        )

    finally:
        await file.close()

# --------------------------------------------------
# 17. GET PENDING DOCUMENT REVIEWS
# --------------------------------------------------

@app.get("/document-reviews/pending")
def get_pending_document_reviews(
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    reviews = get_pending_document_reviews_db()

    return {
        "total_pending": len(reviews),
        "reviews": reviews
    }


# --------------------------------------------------
# 18. UPDATE DOCUMENT REVIEW
# --------------------------------------------------

@app.patch("/document-reviews/{review_id}")
def update_document_review(
    review_id: int,
    request: DocumentReviewUpdateRequest,
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    result = update_document_review_db(
        review_id=review_id,
        reviewer_id=current_user["user_id"],
        review_status=request.review_status,
        reviewer_comment=request.reviewer_comment
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Document review not found"
        )

    return {
        "message": "Document review updated successfully",
        "review_id": review_id,
        "review_status": request.review_status
    }


# --------------------------------------------------
# 19. ML PREDICTION HISTORY
# Only one history endpoint is defined.
# --------------------------------------------------

@app.get("/applications/{customer_id}/risk/history")
def get_risk_prediction_history(
    customer_id: str,
    current_user: dict = Depends(
        require_role("LOAN_OFFICER")
    )
):

    application = get_application_by_customer_id(customer_id)

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Loan application not found"
        )

    history = get_ml_prediction_history_db(customer_id)

    return {
        "customer_id": customer_id,
        "total_predictions": len(history),
        "history": history
    }
