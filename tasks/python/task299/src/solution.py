def _check(text) -> None:
    if not isinstance(text, str):
        raise TypeError("text must be a str")


def suffix_array(text: str) -> list:
    _check(text)
    n = len(text)
    if n == 0:
        return []
    rank = [ord(ch) for ch in text]
    sa = list(range(n))
    k = 1
    while True:
        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)  # noqa: E731
        sa.sort(key=key)
        new_rank = [0] * n
        for j in range(1, n):
            new_rank[sa[j]] = new_rank[sa[j - 1]] + (1 if key(sa[j]) != key(sa[j - 1]) else 0)
        rank = new_rank
        if rank[sa[-1]] == n - 1:
            break
        k *= 2
    return sa


def lcp_array(text: str, sa: list) -> list:
    _check(text)
    n = len(text)
    if n == 0:
        return []
    pos = [0] * n
    for i, s in enumerate(sa):
        pos[s] = i
    lcp = [0] * n
    h = 0
    for i in range(n):
        if pos[i] == 0:
            h = 0
            continue
        j = sa[pos[i] - 1]
        while i + h < n and j + h < n and text[i + h] == text[j + h]:
            h += 1
        lcp[pos[i]] = h
        if h:
            h -= 1
    return lcp


def longest_repeated_substring(text: str) -> str:
    _check(text)
    sa = suffix_array(text)
    lcp = lcp_array(text, sa)
    best_len, best_start = 0, 0
    for j in range(1, len(sa)):
        start = min(sa[j - 1], sa[j])
        if lcp[j] > best_len or (lcp[j] == best_len and lcp[j] and start < best_start):
            best_len, best_start = lcp[j], start
    return text[best_start:best_start + best_len]


def count_occurrences(text: str, pattern: str) -> int:
    _check(text)
    _check(pattern)
    if not pattern or not text:
        return 0
    sa = suffix_array(text)
    m = len(pattern)

    def first_at_least(target: str) -> int:
        lo, hi = 0, len(sa)
        while lo < hi:
            mid = (lo + hi) // 2
            if text[sa[mid]:sa[mid] + m] < target:
                lo = mid + 1
            else:
                hi = mid
        return lo

    lo = first_at_least(pattern)
    hi = lo
    top = len(sa)
    while hi < top:
        mid = (hi + top) // 2
        if text[sa[mid]:sa[mid] + m] == pattern:
            hi = mid + 1
        else:
            top = mid
    return hi - lo
