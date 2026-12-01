import re

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _tokens(text):
    return _TOKEN_RE.findall(text.lower())


class InvertedIndex:
    def __init__(self):
        self._docs = {}
        self._postings = {}

    def add(self, doc_id, text):
        if doc_id in self._docs:
            self.remove(doc_id)
        counts = {}
        for token in _tokens(text):
            counts[token] = counts.get(token, 0) + 1
        self._docs[doc_id] = counts
        for token, count in counts.items():
            self._postings.setdefault(token, {})[doc_id] = count

    def remove(self, doc_id):
        if doc_id not in self._docs:
            raise KeyError(doc_id)
        for token in self._docs.pop(doc_id):
            posting = self._postings[token]
            del posting[doc_id]
            if not posting:
                del self._postings[token]

    def search(self, query):
        terms = sorted(set(_tokens(query)))
        if not terms:
            return []
        candidates = None
        for term in terms:
            posting = self._postings.get(term, {})
            ids = set(posting)
            candidates = ids if candidates is None else candidates & ids
            if not candidates:
                return []
        scores = {
            doc_id: sum(self._postings[term][doc_id] for term in terms)
            for doc_id in candidates
        }
        return sorted(candidates, key=lambda doc_id: (-scores[doc_id], doc_id))

    def term_frequency(self, term):
        return len(self._postings.get(term.lower(), {}))
