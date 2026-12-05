import re


UNKNOWN_VALUES = {
    "",
    "unknown",
    "unknown person",
    "unknown accused",
    "not known",
    "not identified",
    "unidentified",
    "none",
    "n/a",
}


def normalize_text(value):
    """Normalize text for comparison."""

    if value is None:
        return ""

    if isinstance(value, dict):

        value = " ".join(
            str(v)
            for v in value.values()
            if v is not None
        )

    return re.sub(
        r"\s+",
        " ",
        str(value).lower().strip()
    )


def normalize_list(values):
    """Normalize a list of values."""

    if not isinstance(values, list):
        return set()

    result = set()

    for value in values:

        text = normalize_text(value)

        if text and text not in UNKNOWN_VALUES:

            result.add(text)

    return result


def text_similarity(text_a, text_b):
    """
    Word-overlap similarity.
    Returns 0 to 1.
    """

    words_a = set(
        re.findall(
            r"\b[a-z0-9]+\b",
            normalize_text(text_a)
        )
    )

    words_b = set(
        re.findall(
            r"\b[a-z0-9]+\b",
            normalize_text(text_b)
        )
    )

    if not words_a or not words_b:
        return 0

    common = words_a & words_b

    return len(common) / min(
        len(words_a),
        len(words_b)
    )


def list_similarity(list_a, list_b):
    """
    Find strongest similarity between two lists.
    """

    if not list_a or not list_b:
        return 0

    highest = 0

    for a in list_a:

        for b in list_b:

            similarity = text_similarity(
                a,
                b
            )

            if similarity > highest:
                highest = similarity

    return highest


def get_similar_items(list_a, list_b, threshold=0.30):
    """
    Return human-readable similar items.
    """

    matches = []

    for a in list_a:

        for b in list_b:

            similarity = text_similarity(
                a,
                b
            )

            if similarity >= threshold:

                if a not in matches:
                    matches.append(a)

                if b not in matches:
                    matches.append(b)

    return matches


def find_links(firs, target_fir_id=None):
    """
    Find meaningful cross-FIR connections.

    If target_fir_id is supplied, only connections
    involving that FIR are returned.

    Connection logic:
    - Modus operandi is the strongest signal.
    - Accused information is the second signal.
    - Crime type and location do NOT create connections.
    - Weak/general similarities are ignored.
    """

    links = []

    for i in range(len(firs)):

        for j in range(
            i + 1,
            len(firs)
        ):

            fir_a = firs[i]
            fir_b = firs[j]

            id_a = fir_a.get(
                "fir_id",
                f"FIR-{i + 1}"
            )

            id_b = fir_b.get(
                "fir_id",
                f"FIR-{j + 1}"
            )

            # If a specific FIR was selected,
            # ignore unrelated pairs.
            if target_fir_id is not None:

                if (
                    id_a != target_fir_id
                    and
                    id_b != target_fir_id
                ):
                    continue

            accused_a = normalize_list(
                fir_a.get(
                    "accused",
                    []
                )
            )

            accused_b = normalize_list(
                fir_b.get(
                    "accused",
                    []
                )
            )

            mo_a = normalize_list(
                fir_a.get(
                    "modus_operandi",
                    []
                )
            )

            mo_b = normalize_list(
                fir_b.get(
                    "modus_operandi",
                    []
                )
            )

            accused_similarity = list_similarity(
                accused_a,
                accused_b
            )

            mo_similarity = list_similarity(
                mo_a,
                mo_b
            )

            # -------------------------------------------------
            # CONNECTION RULE
            # -------------------------------------------------
            #
            # MO is more important.
            #
            # Strong MO alone can establish a connection.
            #
            # If MO is moderate, the accused must also match.
            #
            # Generic crime type/location never establishes
            # a connection.
            # -------------------------------------------------

            strong_mo = (
                mo_similarity >= 0.50
            )

            very_strong_mo = (
                mo_similarity >= 0.75
            )

            matching_accused = (
                accused_similarity >= 0.75
            )

            moderate_accused = (
                accused_similarity >= 0.50
            )

            connected = False

            if very_strong_mo:

                connected = True

            elif (
                strong_mo
                and matching_accused
            ):

                connected = True

            elif (
                mo_similarity >= 0.30
                and moderate_accused
            ):

                connected = True

            if not connected:
                continue

            # -------------------------------------------------
            # HUMAN-READABLE CONNECTION DETAILS
            # -------------------------------------------------

            common_accused = get_similar_items(
                accused_a,
                accused_b,
                threshold=0.50
            )

            similar_mo = get_similar_items(
                mo_a,
                mo_b,
                threshold=0.30
            )

            links.append(
                {
                    "fir_a": id_a,
                    "fir_b": id_b,
                    "common_accused": common_accused,
                    "similar_mo": similar_mo,
                }
            )

    return links