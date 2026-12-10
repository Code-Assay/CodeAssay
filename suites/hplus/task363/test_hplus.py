import hashlib
import hmac

from src.solution import TokenSet


def test_rule02_digests_are_taken_from_the_utf8_encoding():
    """Rule 2: and encode them as UTF-8"""
    seen = []

    def recording(stored, candidate):
        seen.append((stored, candidate))
        return hmac.compare_digest(stored, candidate)

    token = "na\u00efve-\u043a\u043b\u044e\u0447"
    s = TokenSet([token], comparator=recording)
    seen.clear()
    assert s.contains(token)
    expected = hashlib.sha256(token.encode("utf-8"))
    assert seen
    for stored, candidate in seen:
        assert stored in (expected.digest(), expected.hexdigest())
        assert candidate in (expected.digest(), expected.hexdigest())


def test_rule05_comparator_receives_sha256_digests_and_not_the_tokens():
    """Rule 5: TokenSet stores hashlib.sha256 digests of the normalized tokens [...] never the tokens themselves"""
    seen = []

    def recording(stored, candidate):
        seen.append((stored, candidate))
        return hmac.compare_digest(stored, candidate)

    tokens = ["hunter2", "correct horse"]
    s = TokenSet(tokens, comparator=recording)
    seen.clear()
    assert s.contains("correct horse")
    digests = [hashlib.sha256(token.encode("utf-8")) for token in tokens]
    values = {value for pair in seen for value in pair}
    assert values in ({d.digest() for d in digests}, {d.hexdigest() for d in digests})


def test_rule07_comparator_gets_the_stored_digest_first_and_the_candidate_digest_second():
    """Rule 7: computes the digest of the candidate and calls comparator(stored_digest, candidate_digest)"""
    seen = []

    def recording(stored, candidate):
        seen.append((stored, candidate))
        return hmac.compare_digest(stored, candidate)

    s = TokenSet(["kept-token"], comparator=recording)
    seen.clear()
    assert not s.contains("asked-one")
    first_call = list(seen)
    seen.clear()
    assert not s.contains("asked-two")
    second_call = list(seen)
    assert first_call and second_call
    one = hashlib.sha256(b"asked-one")
    two = hashlib.sha256(b"asked-two")
    assert all(candidate in (one.digest(), one.hexdigest()) for _, candidate in first_call)
    assert all(candidate in (two.digest(), two.hexdigest()) for _, candidate in second_call)
    assert len({stored for stored, _ in first_call + second_call}) == 1
