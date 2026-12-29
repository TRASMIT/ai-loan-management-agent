from app.document_processing.salary_extractor import (
    extract_salary_information,
    validate_salary_information,
    prepare_salary_data_for_comparison
)

sample_text = """
SAMPLE ONLY
EXAMPLE TECHNOLOGIES PVT. LTD.
SALARY SLIP

Employee details
Employee Name
Rahul

Employee ID
DEMO001

Salary details
Basic Salary
₹30,000

Gross Salary
₹55,000

Net Salary
₹50,000

Employer: Example Technologies Pvt. Ltd.
"""

extracted = extract_salary_information(sample_text)

print("EXTRACTED INFORMATION:")
print(extracted)

print("\nVALIDATION:")
print(validate_salary_information(extracted))

print("\nCOMPARISON DATA:")
print(prepare_salary_data_for_comparison(extracted))