DOCUMENT_KEYWORDS = {
    "SALARY_SLIP": [
        "salary slip",
        "payslip",
        "pay slip",
        "basic salary",
        "net salary",
        "gross salary"
    ],

    "BANK_STATEMENT": [
        "bank statement",
        "account statement",
        "opening balance",
        "closing balance",
        "transaction details"
    ],

    "IDENTITY_DOCUMENT": [
        "identity card",
        "date of birth",
        "government of india",
        "identity number"
    ],
    "ADDRESS_PROOF": [
        "address proof",
        "billing address",
        "service address",
        "permanent address"
    ]
}

def classify_document(text):
    if not text or not text.strip():
        return{
            "document_type": "UNKNOWN",
            "confidence": 0.0,
            "matched_keywords":[]
        }
    normalized_text = text.casefold()
    scores = {}

    for document_type, keywords in DOCUMENT_KEYWORDS.items():
        matched = [
            keyword
            for keyword in keywords
            if keyword in normalized_text
        ]

        scores[document_type] = matched

    best_type = max(
        scores,
        key=lambda key: len(scores[key])
    )
    matched_keywords = scores[best_type]

    if not matched_keywords:
        return{
            "document_type": "UNKNOWN",
            "confidence":0.0,
            "matched_keywords": []
        }
    confidence = len(matched_keywords)/len(DOCUMENT_KEYWORDS[best_type])

    return{
        "document_type": best_type,
        "confidence": round(confidence, 2),
        "matched_keywords": matched_keywords
    }