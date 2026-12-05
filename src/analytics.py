from collections import Counter


def crime_summary(firs):
    return dict(
        Counter(
            fir.get("crime_type", "Unknown")
            for fir in firs
        )
    )


def station_summary(firs):
    return dict(
        Counter(
            fir.get("station", "Unknown")
            for fir in firs
        )
    )


def mo_summary(firs):
    counts = Counter()

    for fir in firs:
        for mo in fir.get("modus_operandi", []):

            if isinstance(mo, dict):
                mo = " ".join(
                    str(v)
                    for v in mo.values()
                )

            counts[str(mo)] += 1

    return dict(counts)


def victim_summary(firs):
    return dict(
        Counter(
            fir.get(
                "victim_profile",
                "Unknown"
            )
            for fir in firs
        )
    )


def build_clusters(firs, links):
    graph = {}

    for fir in firs:
        fir_id = fir.get("fir_id")
        graph.setdefault(fir_id, set())

    for link in links:
        a = link["fir_a"]
        b = link["fir_b"]

        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, set()).add(a)

    clusters = []
    visited = set()

    for node in graph:

        if node in visited:
            continue

        stack = [node]
        cluster = []

        while stack:

            current = stack.pop()

            if current in visited:
                continue

            visited.add(current)
            cluster.append(current)

            for neighbour in graph.get(
                current,
                set()
            ):
                if neighbour not in visited:
                    stack.append(neighbour)

        if len(cluster) > 1:
            clusters.append(cluster)

    return clusters