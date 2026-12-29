from app.database.db import (
    insert_application,
    get_all_applications,
    get_application_by_customer_id,
    update_application,
    delete_application
    )
from app.services.loan_calculations import check_loan_eligibility
from app.database.db import(
    update_application_status_db,
    get_application_status_history_db
)

def create_application_service(applicant, owner_user_id):
    applicant_data = applicant.copy()

    applicant_data["owner_user_id"] = owner_user_id

    insert_application(applicant_data)

    return {
        "message": "Loan application created successfully",
        "customer_id": applicant_data["customer_id"],
        "owner_user_id": owner_user_id
    }
def get_all_applications_service():
    applications = get_all_applications()
    return{
        "total_applications": len(applications),
        "applications": applications
    }

def get_application_service(customer_id):
    application = get_application_by_customer_id(customer_id)
    if application is None:
        return None
    return application

def assess_application_service(customer_id):

    application = get_application_by_customer_id(customer_id)

    if application is None:
        return None

    assessment = check_loan_eligibility(application)

    return {
        "customer_id": customer_id,
        "customer_name": application["name"],
        "assessment_status": "PRELIMINARY",
        **assessment,
        "next_step": "Human loan officer review required"
    }

ALLOWED_STATUS_TRANSITIONS = {
    "SUBMITTED": ["DOCUMENT_REVIEW"],
    "DOCUMENT_REVIEW": ["ELIGIBILITY_REVIEW"],
    "ELIGIBILITY_REVIEW": ["PENDING_HUMAN_REVIEW"],
    "PENDING_HUMAN_REVIEW": ["APPROVED", "REJECTED"],
    "APPROVED": [],
    "REJECTED": []
}

def change_application_status_service(
        customer_id,
        new_status,
        changed_by,
        reason=None
):
    if new_status not in ALLOWED_STATUS_TRANSITIONS:
        raise ValueError("Invalid application status")
    if not isinstance(changed_by, str) or not changed_by.strip():
        raise ValueError("changed_by is required")
    if reason is not None and not isinstance(reason, str):
        raise ValueError("Reason must be a string")

    application = get_application_by_customer_id(customer_id)
    if application is None:
        return None
    current_status = application["application_status"]
    if current_status not in ALLOWED_STATUS_TRANSITIONS:
        raise ValueError("Application has an invalid current status")

    allowed_next = ALLOWED_STATUS_TRANSITIONS[current_status]
    if new_status not in allowed_next:
        raise ValueError(
            f"Cannot change status from {current_status} to {new_status}"
        )
    updated = update_application_status_db(
        customer_id,
        new_status,
        changed_by,
        reason
    )
    if not updated:
        return None
    return{
        "customer_id": customer_id,
        "old_status": current_status,
        "new_status": new_status,
        "changed_by": changed_by,
        "message": "Application status updated successfully"
    }

def get_application_status_service(customer_id):
    application = get_application_by_customer_id(customer_id)
    if application is None:
        return None
    return{
        "customer_id": customer_id,
        "application_status": application["application_status"]
    }

def get_application_history_service(customer_id):
    application = get_application_by_customer_id(customer_id)
    if application is None:
        return None
    history = get_application_status_history_db(customer_id)
    return{
        "customer_id": customer_id,
        "history": history
    }

def get_customer_application_service(
        customer_id,
        current_user_id
):
    application = get_application_by_customer_id(customer_id)
    if application is None:
        return None
    if application["owner_user_id"] != current_user_id:
        return None
    return application

def assess_customer_application_service(customer_id, current_user_id):
    application = get_customer_application_service(customer_id, current_user_id)
    if application is None:
        return None
    assessment = check_loan_eligibility(application)
    return {
        "customer_id":customer_id,
        "customer_name": application["name"],
        "assessment_status": "PRELIMINARY",
        **assessment,
        "next_step": "Human loan officer review required"

    }

def get_customer_application_status_service(customer_id, current_user_id):
    application = get_customer_application_service(customer_id, current_user_id)
    if application is None:
        return None
    return get_application_status_service(customer_id)

def get_customer_application_history_service(customer_id, current_user_id):
    application = get_customer_application_service(customer_id,current_user_id)
    if application is None:
        return None
    return get_application_history_service(customer_id)
