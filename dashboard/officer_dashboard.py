import streamlit as st
import requests
import pandas as pd
import extra_streamlit_components as stx
import os
from datetime import datetime, timedelta
from streamlit.errors import StreamlitSecretNotFoundError

try:
    API_URL = st.secrets.get(
        "API_URL",
        os.getenv("API_URL", "http://127.0.0.1:8000")
    )
except StreamlitSecretNotFoundError:
    API_URL = os.getenv(
        "API_URL",
        "http://127.0.0.1:8000"
    )

API_URL = API_URL.rstrip("/")

cookie_manager = stx.CookieManager(key="auth_cookie_manager")

AUTH_COOKIE_NAME = "loan_access_token"

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Loan Management System",
    page_icon="🏦",
    layout="wide"
)


def display_document_review(review):

    extracted = review.get("extracted_data") or {}
    validation = review.get("validation_data") or {}
    discrepancy = review.get("discrepancy_data") or {}

    st.write("File:", review.get("file_name", "Unknown"))
    st.write("Document Type:", review.get("document_type"))
    st.write("Status:", review.get("review_status"))

    st.markdown("### Extracted Document Information")

    if extracted:
        st.json(extracted)
    else:
        st.warning("No information was extracted.")

    st.markdown("### Missing Fields")

    missing_fields = validation.get("missing_fields", [])

    if not validation:
        st.info("No validation information available.")
    elif missing_fields:
        for field in missing_fields:
            st.warning(f"Missing: {field}")
    else:
        st.success("No missing fields reported.")

    if validation:
        st.markdown("### Validation Results")
        st.json(validation)

    st.markdown("### Discrepancies")

    discrepancies = discrepancy.get("discrepancies", [])

    if not discrepancy:
        st.info("No discrepancy information available.")

    elif discrepancies:
        for item in discrepancies:
            st.error(
                f"**{item.get('field', 'Unknown field')}**\n\n"
                f"Application value: {item.get('application_value')}\n\n"
                f"Document value: {item.get('document_value')}"
            )

    elif discrepancy.get("requires_human_review"):
        st.warning(
            "Human review is required, but no discrepancies were listed."
        )

    else:
        st.success("No discrepancies reported.")

    if discrepancy:
        st.markdown("### Complete Discrepancy Report")
        st.json(discrepancy)


st.title("Loan Management System")
st.subheader("Loan Officer Dashboard")


# --------------------------------------------------
# 2. SESSION STATE
# --------------------------------------------------

# Initialize session state
if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None

if "logout_requested" not in st.session_state:
    st.session_state.logout_requested = False


# Restore login after browser refresh
if (
    not st.session_state.token
    and not st.session_state.logout_requested
):
    saved_token = cookie_manager.get(AUTH_COOKIE_NAME)

    if saved_token:
        try:
            profile_response = requests.get(
                f"{API_URL}/auth/me",
                headers={
                    "Authorization": f"Bearer {saved_token}"
                },
                timeout=15
            )

            if profile_response.status_code == 200:
                user = profile_response.json()

                if user.get("role") == "LOAN_OFFICER":
                    st.session_state.token = saved_token
                    st.session_state.user = user
                else:
                    cookie_manager.delete(AUTH_COOKIE_NAME)

            else:
                cookie_manager.delete(AUTH_COOKIE_NAME)

        except requests.RequestException:
            st.warning(
                "Unable to verify your saved session. "
                "Please try again."
            )

# --------------------------------------------------
# 3. AUTHENTICATION
# --------------------------------------------------

def login(username, password):
    response = requests.post(
        f"{API_URL}/auth/login",
        data={
            "username": username,
            "password": password
        },
        timeout=15
    )

    if response.status_code != 200:
        st.error("Invalid username or password.")
        return False

    token = response.json().get("access_token")

    if not token:
        st.error("Authentication token was not received.")
        return False

    profile_response = requests.get(
        f"{API_URL}/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        },
        timeout=15
    )

    if profile_response.status_code != 200:
        st.error("Unable to retrieve officer profile.")
        return False

    user = profile_response.json()

    if user.get("role") != "LOAN_OFFICER":
        st.error("Only loan officers can access this dashboard.")
        return False

    # Save authentication in Streamlit session
    st.session_state.token = token
    st.session_state.user = user
    st.session_state.logout_requested = False

    # Save authentication in browser cookie
    cookie_manager.set(
        AUTH_COOKIE_NAME,
        token,
        expires_at=datetime.now() + timedelta(minutes=30)
    )

    return True


# --------------------------------------------------
# 4. API REQUEST HELPERS
# --------------------------------------------------

def get_headers():
    return {
        "Authorization": f"Bearer {st.session_state.token}"
    }


def handle_auth_error(response):
    if response.status_code == 401:
        cookie_manager.delete(AUTH_COOKIE_NAME)

        st.session_state.token = None
        st.session_state.user = None
        st.session_state.logout_requested = True

        st.error("Session expired. Please log in again.")
        st.rerun()

def api_get(endpoint):

    response = requests.get(
        f"{API_URL}{endpoint}",
        headers=get_headers(),
        timeout=20
    )

    handle_auth_error(response)

    response.raise_for_status()

    return response.json()


def api_post(endpoint, payload):

    response = requests.post(
        f"{API_URL}{endpoint}",
        headers=get_headers(),
        json=payload,
        timeout=30
    )

    handle_auth_error(response)

    response.raise_for_status()

    return response.json()


def api_patch(endpoint, payload):

    response = requests.patch(
        f"{API_URL}{endpoint}",
        headers=get_headers(),
        json=payload,
        timeout=20
    )

    handle_auth_error(response)

    response.raise_for_status()

    return response.json()


def api_post_file(endpoint, uploaded_file):

    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            uploaded_file.type or "application/pdf"
        )
    }

    response = requests.post(
        f"{API_URL}{endpoint}",
        headers=get_headers(),
        files=files,
        timeout=120
    )

    handle_auth_error(response)

    response.raise_for_status()

    return response.json()


# --------------------------------------------------
# 5. FINANCIAL ASSESSMENT
# --------------------------------------------------

def find_value(data, possible_keys):

    if isinstance(data, dict):

        for key in possible_keys:

            if key in data and data[key] is not None:
                return data[key]

        for value in data.values():

            result = find_value(value, possible_keys)

            if result is not None:
                return result

    elif isinstance(data, list):

        for value in data:

            result = find_value(value, possible_keys)

            if result is not None:
                return result

    return None


def display_financial_assessment(application, assessment):

    st.subheader("Financial Assessment")

    income = float(
        application.get(
            "monthly_income",
            application.get("income", 0)
        ) or 0
    )

    expenses = float(
        application.get(
            "monthly_expenses",
            application.get("expenses", 0)
        ) or 0
    )

    existing_emi = float(
        application.get("existing_emi", 0) or 0
    )

    st.subheader("Assessment Details")

    st.json(assessment)

    disposable_income = find_value(
        assessment,
        ["disposable_income"]
    )

    proposed_emi = find_value(
        assessment,
        ["proposed_emi"]
    )

    dti = find_value(
        assessment,
        ["dti", "debt_to_income_ratio"]
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Monthly Income",
            f"₹{income:,.2f}"
        )

        st.metric(
            "Monthly Expenses",
            f"₹{expenses:,.2f}"
        )

    with col2:

        st.metric(
            "Existing EMI",
            f"₹{existing_emi:,.2f}"
        )

        if disposable_income is not None:

            st.metric(
                "Disposable Income",
                f"₹{float(disposable_income):,.2f}"
            )

    if proposed_emi is not None:

        st.metric(
            "Proposed EMI",
            f"₹{float(proposed_emi):,.2f}"
        )

    if dti is not None:

        dti_value = float(dti)

        dti_percentage = (
            dti_value * 100
            if dti_value <= 1
            else dti_value
        )

        st.metric(
            "Debt-to-Income Ratio",
            f"{dti_percentage:.2f}%"
        )

        st.progress(
            min(max(dti_percentage / 100, 0.0), 1.0)
        )

    chart_data = {
        "Category": [
            "Monthly Income",
            "Monthly Expenses",
            "Existing EMI"
        ],
        "Amount": [
            income,
            expenses,
            existing_emi
        ]
    }

    if proposed_emi is not None:

        chart_data["Category"].append("Proposed EMI")

        chart_data["Amount"].append(
            float(proposed_emi)
        )

    st.subheader("Monthly Financial Breakdown")

    st.bar_chart(
        pd.DataFrame(chart_data),
        x="Category",
        y="Amount"
    )

    if (
        disposable_income is None
        or proposed_emi is None
        or dti is None
    ):

        st.warning(
            "Some assessment values were not found. "
            "Inspect the API response and check the field names."
        )


# --------------------------------------------------
# 6. ML RISK PREDICTION DISPLAY
# --------------------------------------------------

def display_risk_prediction(result):

    st.subheader("ML Risk Prediction")

    predicted_class = result["predicted_class"]

    probability = float(
        result["default_probability"]
    )

    model_signal = result["model_signal"]

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Predicted Class",
            predicted_class
        )

    with col2:

        st.metric(
            "Estimated Default Probability",
            f"{probability * 100:.2f}%"
        )

    st.write("Model Signal:")

    if model_signal == "HIGHER_RISK_SIGNAL":

        st.warning(
            "The experimental model produced a higher-risk signal."
        )

    elif model_signal == "LOWER_RISK_SIGNAL":

        st.success(
            "The experimental model produced a lower-risk signal."
        )

    else:

        st.info(f"Model signal: {model_signal}")

    st.progress(
        min(max(probability, 0.0), 1.0)
    )

    st.info(
        result.get(
            "disclaimer",
            "Experimental prediction only. Not a credit decision."
        )
    )

    st.caption(
        "This model was trained on synthetic data. "
        "Its probability is not validated for real-world lending "
        "and must not determine loan approval or rejection."
    )


# --------------------------------------------------
# 7. LOGIN INTERFACE
# --------------------------------------------------

if not st.session_state.token:

    st.subheader("Officer Login")

    username = st.text_input("Username")
    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        try:
            if login(username, password):
                st.success("Login successful!")
                st.rerun()

        except requests.RequestException as error:
            st.error(f"Connection error: {error}")


# --------------------------------------------------
# 8. OFFICER DASHBOARD
# --------------------------------------------------

else:
    st.title("Officer Dashboard")

    st.write(
        f"Welcome, {st.session_state.user['username']}"
    )

    if st.button("Logout"):

        # Prevent cookie restoration during logout
        st.session_state.logout_requested = True

        # Clear session authentication
        st.session_state.token = None
        st.session_state.user = None

        # Delete browser cookie
        cookie_manager.delete(AUTH_COOKIE_NAME)

        st.rerun()

    st.divider()

    # Keep all your existing dashboard functionality below.


    # --------------------------------------------------
    # 9. DOCUMENT REVIEW MANAGEMENT
    # --------------------------------------------------

    st.header("Pending Document Reviews")

    if "review_message" in st.session_state:

        st.success(
            st.session_state.pop("review_message")
        )

    try:

        result = api_get("/document-reviews/pending")

        reviews = result["reviews"]

        st.metric(
            "Pending Reviews",
            result["total_pending"]
        )

        if reviews:

            for review in reviews:

                review_id = review["review_id"]

                with st.expander(
                    f"Review #{review_id} — {review['customer_id']}"
                ):

                    display_document_review(review)

                    st.divider()

                    with st.form(
                        key=f"review_form_{review_id}"
                    ):

                        decision = st.selectbox(
                            "Review Decision",
                            [
                                "REVIEWED",
                                "NEEDS_CORRECTION"
                            ],
                            key=f"decision_{review_id}"
                        )

                        comment = st.text_area(
                            "Officer Comment",
                            key=f"comment_{review_id}"
                        )

                        submitted = st.form_submit_button(
                            "Submit Review"
                        )

                    if submitted:

                        if (
                            decision == "NEEDS_CORRECTION"
                            and not comment.strip()
                        ):

                            st.warning(
                                "Please explain what needs correction."
                            )

                        else:

                            try:

                                api_patch(
                                    f"/document-reviews/{review_id}",
                                    {
                                        "review_status": decision,
                                        "reviewer_comment": comment.strip()
                                    }
                                )

                                st.session_state.review_message = (
                                    f"Review #{review_id} updated."
                                )

                                st.rerun()

                            except requests.RequestException as error:

                                st.error(
                                    f"Could not update review: {error}"
                                )

        else:

            st.info("No pending document reviews.")

    except requests.RequestException as error:

        st.error(
            f"Could not retrieve document reviews: {error}"
        )

    st.divider()


    # --------------------------------------------------
    # 10. LOAN APPLICATION DASHBOARD
    # --------------------------------------------------

    st.header("Loan Applications")

    try:

        applications = api_get("/applications")

        if isinstance(applications, dict):

            applications = applications.get(
                "applications",
                []
            )

        st.metric(
            "Total Loan Applications",
            len(applications)
        )

        if applications:

            search_query = st.text_input(
                "Search by Customer ID or Name"
            )

            query = search_query.casefold()

            filtered_applications = [

                application

                for application in applications

                if (
                    query in str(
                        application.get("customer_id", "")
                    ).casefold()

                    or query in str(
                        application.get("name", "")
                    ).casefold()
                )
            ]

            for application in filtered_applications:

                customer_id = application["customer_id"]

                with st.expander(
                    f"{customer_id} — {application['name']}"
                ):

                    # ------------------------------------------
                    # APPLICATION DETAILS
                    # ------------------------------------------

                    col1, col2 = st.columns(2)

                    with col1:

                        monthly_income = float(
                            application.get(
                                "monthly_income",
                                application.get("income", 0)
                            ) or 0
                        )

                        monthly_expenses = float(
                            application.get(
                                "monthly_expenses",
                                application.get("expenses", 0)
                            ) or 0
                        )

                        st.write(
                            "**Monthly Income**",
                            f"₹{monthly_income:,.2f}"
                        )

                        st.write(
                            "**Monthly Expenses**",
                            f"₹{monthly_expenses:,.2f}"
                        )

                        st.write(
                            "**Existing EMI**",
                            f"₹{float(application.get('existing_emi', 0) or 0):,.2f}"
                        )

                    with col2:

                        st.write(
                            "**Loan Amount**",
                            f"₹{float(application.get('loan_amount', 0) or 0):,.2f}"
                        )

                        st.write(
                            "**Tenure**",
                            f"{application.get('loan_tenure_months', 0)} months"
                        )

                        st.write(
                            "**Interest Rate**",
                            f"{application.get('annual_interest_rate', 0)}%"
                        )

                    st.write(
                        "**Application Status:**",
                        application.get(
                            "application_status",
                            "Not available"
                        )
                    )

                    st.divider()


                    # ------------------------------------------
                    # 11. AI-GENERATED LOAN ANALYSIS
                    # ------------------------------------------

                    st.subheader(
                        "AI-Generated Loan Analysis"
                    )

                    st.caption(
                        "Upload a salary slip PDF to run the "
                        "document analysis and Gemini-powered agent."
                    )

                    uploaded_salary_slip = st.file_uploader(
                        "Upload salary slip (PDF) for AI analysis",
                        type=["pdf"],
                        key=f"agent_file_{customer_id}"
                    )

                    if st.button(
                        "Generate AI Loan Analysis",
                        key=f"agent_analyze_{customer_id}"
                    ):

                        if uploaded_salary_slip is None:

                            st.warning(
                                "Please upload a salary slip PDF first."
                            )

                        else:

                            try:

                                with st.spinner(
                                    "Analyzing application, verifying "
                                    "documents and generating Gemini report..."
                                ):

                                    agent_result = api_post_file(
                                        f"/applications/{customer_id}/agent/analyze",
                                        uploaded_salary_slip
                                    )

                                st.success(
                                    "AI agent analysis completed."
                                )

                                st.markdown(
                                    "### Financial Assessment"
                                )

                                st.json(
                                    agent_result.get(
                                        "financial_assessment",
                                        {}
                                    )
                                )

                                st.markdown(
                                    "### Document Analysis"
                                )

                                st.json(
                                    agent_result.get(
                                        "document_results",
                                        {}
                                    )
                                )

                                st.markdown(
                                    "### Gemini Analysis"
                                )

                                summary = agent_result.get("summary")

                                if summary:

                                    st.markdown(summary)

                                else:

                                    st.warning(
                                        "No summary was returned."
                                    )

                                st.markdown("### Issues")

                                issues = agent_result.get(
                                    "issues",
                                    []
                                )

                                if issues:

                                    for issue in issues:

                                        st.warning(issue)

                                else:

                                    st.success(
                                        "No technical or processing "
                                        "issues reported."
                                    )

                                if agent_result.get(
                                    "human_review_required",
                                    True
                                ):

                                    st.warning(
                                        "Human loan officer review is "
                                        "mandatory. This AI system does "
                                        "not make the final lending decision."
                                    )

                                else:

                                    st.warning(
                                        "Verify all results manually "
                                        "before taking any action."
                                    )

                            except requests.HTTPError as error:

                                if error.response is not None:

                                    st.error(
                                        f"AI analysis failed "
                                        f"({error.response.status_code}): "
                                        f"{error.response.text}"
                                    )

                                else:

                                    st.error(
                                        f"AI analysis request failed: {error}"
                                    )

                            except requests.RequestException as error:

                                st.error(
                                    "Could not connect to the AI "
                                    f"analysis service: {error}"
                                )


                    st.divider()


                    # ------------------------------------------
                    # 12. FINANCIAL ASSESSMENT
                    # ------------------------------------------

                    st.subheader("Financial Assessment")

                    if st.button(
                        "Assess Application",
                        key=f"assess_{customer_id}"
                    ):

                        try:

                            assessment = api_get(
                                f"/applications/{customer_id}/assessment"
                            )

                            display_financial_assessment(
                                application,
                                assessment
                            )

                        except requests.RequestException as error:

                            st.error(
                                f"Assessment failed: {error}"
                            )

                    st.divider()


                    # ------------------------------------------
                    # 13. EXPERIMENTAL ML RISK ANALYSIS
                    # ------------------------------------------

                    st.subheader(
                        "Experimental ML Risk Analysis"
                    )

                    st.warning(
                        "This model uses synthetic training data. "
                        "It is for technical demonstration only, "
                        "not real credit-risk assessment."
                    )

                    with st.form(
                        key=f"risk_form_{customer_id}"
                    ):

                        st.write(
                            "Enter verified applicant information."
                        )

                        employment_years = st.number_input(
                            "Employment Years",
                            min_value=0,
                            max_value=60,
                            value=0,
                            step=1,
                            key=f"employment_{customer_id}"
                        )

                        existing_monthly_debt = st.number_input(
                            "Total Existing Monthly Debt (₹)",
                            min_value=0.0,
                            value=float(
                                application.get("existing_emi", 0) or 0
                            ),
                            step=500.0,
                            key=f"debt_{customer_id}"
                        )

                        previous_missed_payments = st.number_input(
                            "Previous Missed Payments",
                            min_value=0,
                            value=0,
                            step=1,
                            key=f"missed_{customer_id}"
                        )

                        previous_defaults = st.selectbox(
                            "Previous Defaults",
                            options=[0, 1],
                            format_func=lambda x: (
                                "No" if x == 0 else "Yes"
                            ),
                            key=f"defaults_{customer_id}"
                        )

                        information_verified = st.checkbox(
                            "I have verified these values against "
                            "the applicant's supporting information.",
                            key=f"verified_{customer_id}"
                        )

                        predict_button = st.form_submit_button(
                            "Run Experimental ML Prediction"
                        )

                    if predict_button:

                        if not information_verified:

                            st.warning(
                                "Verify the entered information before "
                                "running the prediction."
                            )

                        else:

                            try:

                                payload = {

                                    "customer_id": customer_id,

                                    "monthly_income": float(
                                        application.get(
                                            "monthly_income",
                                            application.get("income", 0)
                                        ) or 0
                                    ),

                                    "loan_amount": float(
                                        application["loan_amount"]
                                    ),

                                    "loan_tenure_months": int(
                                        application["loan_tenure_months"]
                                    ),

                                    "existing_monthly_debt": float(
                                        existing_monthly_debt
                                    ),

                                    "employment_years": int(
                                        employment_years
                                    ),

                                    "previous_missed_payments": int(
                                        previous_missed_payments
                                    ),

                                    "previous_defaults": int(
                                        previous_defaults
                                    )
                                }

                                with st.spinner(
                                    "Running ML prediction..."
                                ):

                                    risk_result = api_post(
                                        "/risk/predict",
                                        payload
                                    )

                                st.success(
                                    "Prediction generated and saved."
                                )

                                st.write(
                                    "Prediction ID:",
                                    risk_result.get("prediction_id")
                                )

                                display_risk_prediction(
                                    risk_result["result"]
                                )

                            except requests.RequestException as error:

                                st.error(
                                    f"Risk prediction failed: {error}"
                                )

                            except (
                                KeyError,
                                TypeError,
                                ValueError
                            ) as error:

                                st.error(
                                    f"Unexpected prediction data: {error}"
                                )

                    st.divider()


                    # ------------------------------------------
                    # 14. ML PREDICTION HISTORY
                    # ------------------------------------------

                    st.subheader(
                        "ML Prediction History"
                    )

                    if st.button(
                        "View Prediction History",
                        key=f"history_{customer_id}"
                    ):

                        try:

                            history_result = api_get(
                                f"/applications/{customer_id}/risk/history"
                            )

                            history = history_result["history"]

                            st.metric(
                                "Total Predictions",
                                history_result["total_predictions"]
                            )

                            if history:

                                history_df = pd.DataFrame(history)

                                history_df[
                                    "default_probability_percent"
                                ] = (
                                    history_df["default_probability"] * 100
                                )

                                if "created_at" in history_df.columns:

                                    history_df["created_at"] = (
                                        pd.to_datetime(
                                            history_df["created_at"],
                                            errors="coerce"
                                        )
                                    )

                                    history_df = (
                                        history_df.sort_values(
                                            "created_at"
                                        )
                                    )

                                    chart_df = history_df[
                                        [
                                            "created_at",
                                            "default_probability_percent"
                                        ]
                                    ].dropna()

                                    if not chart_df.empty:

                                        st.subheader(
                                            "Default Probability Trend"
                                        )

                                        st.line_chart(
                                            chart_df,
                                            x="created_at",
                                            y="default_probability_percent"
                                        )

                                display_columns = [

                                    column

                                    for column in [
                                        "prediction_id",
                                        "officer_id",
                                        "model_version",
                                        "predicted_class",
                                        "default_probability_percent",
                                        "model_signal",
                                        "created_at"
                                    ]

                                    if column in history_df.columns
                                ]

                                st.subheader(
                                    "Prediction Records"
                                )

                                st.dataframe(
                                    history_df[display_columns],
                                    use_container_width=True,
                                    hide_index=True
                                )

                                for _, prediction in history_df.iterrows():

                                    with st.container(border=True):

                                        st.write(
                                            f"**Prediction #{prediction['prediction_id']}**"
                                        )

                                        st.write(
                                            "Officer:",
                                            prediction.get("officer_id")
                                        )

                                        st.write(
                                            "Model Version:",
                                            prediction.get("model_version")
                                        )

                                        st.json(
                                            prediction.get(
                                                "input_data",
                                                {}
                                            )
                                        )

                            else:

                                st.info(
                                    "No prediction history available."
                                )

                        except requests.RequestException as error:

                            st.error(
                                f"Could not retrieve history: {error}"
                            )

                        except (
                            KeyError,
                            TypeError,
                            ValueError
                        ) as error:

                            st.error(
                                f"Unexpected history response: {error}"
                            )

        else:

            st.info("No loan applications found.")

    except requests.RequestException as error:

        st.error(
            f"Could not retrieve loan applications: {error}"
        )
