def extract_fir_text(fir):
    """Extract FIR narrative text from a JSON record."""

    if isinstance(fir, str):
        return fir.strip()

    if not isinstance(fir, dict):
        return ""

    possible_fields = [
        "text",
        "description",
        "narrative",
        "fir_text",
        "complaint",
        "details",
        "content",
        "statement",
        "incident_description"
    ]

    for field in possible_fields:
        value = fir.get(field)

        if value is not None and str(value).strip():
            return str(value).strip()

    # Fallback: combine all string fields
    values = []

    for key, value in fir.items():
        if isinstance(value, str) and value.strip():
            values.append(f"{key}: {value}")

    return "\n".join(values).strip()


def extract_fir(fir):
    return extract_fir_text(fir)