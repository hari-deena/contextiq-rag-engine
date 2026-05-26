def rewrite_query(
    query: str
) -> str:
    """
    Simple enterprise fallback rewrite.
    """

    query = query.strip()

    replacements = {

        "email id": "email",
        "mail": "email",
        "err": "error",
        "issue": "problem",
    }

    lowered = query.lower()

    for old, new in replacements.items():

        lowered = lowered.replace(
            old,
            new
        )

    return lowered