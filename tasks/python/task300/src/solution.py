WHITESPACE = " \t\n"


def split_words(text: str) -> list:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    words: list = []
    buf: list = []
    in_word = False
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in WHITESPACE:
            if in_word:
                words.append("".join(buf))
                buf, in_word = [], False
            i += 1
        elif ch == "#" and not in_word:
            while i < n and text[i] != "\n":
                i += 1
        elif ch == "'":
            end = text.find("'", i + 1)
            if end < 0:
                raise ValueError("unterminated single quote")
            buf.append(text[i + 1:end])
            in_word = True
            i = end + 1
        elif ch == '"':
            i += 1
            in_word = True
            while True:
                if i >= n:
                    raise ValueError("unterminated double quote")
                c = text[i]
                if c == "\\" and i + 1 < n and text[i + 1] in '"\\':
                    buf.append(text[i + 1])
                    i += 2
                elif c == '"':
                    i += 1
                    break
                else:
                    buf.append(c)
                    i += 1
        elif ch == "\\":
            if i + 1 >= n:
                raise ValueError("trailing backslash")
            buf.append(text[i + 1])
            in_word = True
            i += 2
        else:
            buf.append(ch)
            in_word = True
            i += 1
    if in_word:
        words.append("".join(buf))
    return words
