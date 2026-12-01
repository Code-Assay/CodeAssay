def osa_distance(a: str, b: str) -> int:
    if not isinstance(a, str) or not isinstance(b, str):
        raise TypeError("inputs must be str")
    n, m = len(a), len(b)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[n][m]


def similarity(a: str, b: str) -> float:
    if not isinstance(a, str) or not isinstance(b, str):
        raise TypeError("inputs must be str")
    longest = max(len(a), len(b))
    if longest == 0:
        return 1.0
    return round(1 - osa_distance(a, b) / longest, 4)


def closest(word: str, candidates: list, max_distance: int) -> list:
    if not isinstance(word, str) or not isinstance(candidates, list) or any(not isinstance(c, str) for c in candidates):
        raise TypeError("word must be a str and candidates a list of str")
    if isinstance(max_distance, bool) or not isinstance(max_distance, int) or max_distance < 0:
        raise ValueError("max_distance must be a non-negative int")
    scored = []
    for index, candidate in enumerate(candidates):
        distance = osa_distance(word, candidate)
        if distance <= max_distance:
            scored.append((distance, index, candidate))
    scored.sort(key=lambda item: (item[0], item[1]))
    return [candidate for _, _, candidate in scored]
