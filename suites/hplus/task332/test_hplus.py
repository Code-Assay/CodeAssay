import pytest

from src.solution import docstring_arg_issues


def test_rule02_method_of_a_class_is_examined():
    """Rule 2: function and method"""
    source = (
        "class Shape:\n"
        "    def resize(self, scale):\n"
        '        """Resize.\n'
        "\n"
        "        Args:\n"
        "            scale: the new scale\n"
        "            factor: not a parameter\n"
        '        """\n'
    )
    issues = docstring_arg_issues(source)
    assert len(issues) == 1
    assert issues[0].endswith("documents unknown argument factor")


def test_rule04_definition_inside_if_block_is_examined():
    """Rule 4: including definitions inside if"""
    top_level = (
        "if DEBUG:\n"
        "    def launch(cmd, env):\n"
        '        """Launch.\n'
        "\n"
        "        Args:\n"
        "            cmd: the command\n"
        '        """\n'
    )
    assert docstring_arg_issues(top_level) == ["line 2: launch is missing documentation for env"]
    in_function = (
        "def setup():\n"
        "    if ready:\n"
        "        def hook(event):\n"
        '            """Hook.\n'
        "\n"
        "            Args:\n"
        "                evt: not a parameter\n"
        '            """\n'
    )
    assert docstring_arg_issues(in_function) == [
        "line 3: setup.hook documents unknown argument evt",
        "line 3: setup.hook is missing documentation for event",
    ]


def test_rule05_definition_inside_for_block_is_examined():
    """Rule 5: for,"""
    source = (
        "for attempt in range(3):\n"
        "    def retry(delay):\n"
        '        """Retry.\n'
        "\n"
        "        Args:\n"
        "            pause: not a parameter\n"
        '        """\n'
    )
    assert docstring_arg_issues(source) == [
        "line 2: retry documents unknown argument pause",
        "line 2: retry is missing documentation for delay",
    ]


def test_rule06_definition_inside_while_block_is_examined():
    """Rule 6: while,"""
    source = (
        "while True:\n"
        "    def poll(queue, limit):\n"
        '        """Poll.\n'
        "\n"
        "        Args:\n"
        "            queue: the source\n"
        '        """\n'
        "    break\n"
    )
    assert docstring_arg_issues(source) == ["line 2: poll is missing documentation for limit"]


def test_rule07_definition_inside_try_block_is_examined():
    """Rule 7: try,"""
    source = (
        "try:\n"
        "    def parse(text, strict):\n"
        '        """Parse.\n'
        "\n"
        "        Args:\n"
        "            text: the input\n"
        "            mode: not a parameter\n"
        '        """\n'
        "except ImportError:\n"
        "    pass\n"
    )
    assert docstring_arg_issues(source) == [
        "line 2: parse documents unknown argument mode",
        "line 2: parse is missing documentation for strict",
    ]


def test_rule08_definition_inside_with_block_is_examined():
    """Rule 8: and with blocks)"""
    source = (
        "with lock:\n"
        "    def emit(record):\n"
        '        """Emit.\n'
        "\n"
        "        Args:\n"
        "            entry: not a parameter\n"
        '        """\n'
    )
    assert docstring_arg_issues(source) == [
        "line 2: emit documents unknown argument entry",
        "line 2: emit is missing documentation for record",
    ]


def test_rule09_header_line_with_other_text_is_not_a_section():
    """Rule 9: a line whose stripped text is exactly"""
    text_after = (
        "def scale(value):\n"
        '    """Scale a value.\n'
        "\n"
        "    Args: see the module documentation\n"
        '    """\n'
    )
    assert docstring_arg_issues(text_after) == []
    text_before = (
        "def plot(data, **style):\n"
        '    """Plot the data.\n'
        "\n"
        "    Keyword Args:\n"
        "        color: the line color\n"
        '    """\n'
    )
    assert docstring_arg_issues(text_before) == []


def test_rule11_arguments_header_starts_a_section():
    """Rule 11: or 'Arguments:'"""
    source = (
        "def connect(host, port):\n"
        '    """Connect.\n'
        "\n"
        "    Arguments:\n"
        "        host: the server name\n"
        "        retries: not a parameter\n"
        '    """\n'
    )
    assert docstring_arg_issues(source) == [
        "line 1: connect documents unknown argument retries",
        "line 1: connect is missing documentation for port",
    ]


def test_rule14_entries_with_one_or_two_asterisks_are_read():
    """Rule 14: optionally prefixed by one or two asterisks"""
    source = (
        "def merge(*parts, **options):\n"
        '    """Merge.\n'
        "\n"
        "    Args:\n"
        "        *parts: the pieces\n"
        "        **options (dict): the settings\n"
        '    """\n'
    )
    assert docstring_arg_issues(source) == []


def test_rule15_entry_after_a_continuation_line_is_read():
    """Rule 15: continuation lines that do not match this shape are ignored"""
    deeper = (
        "def copy(src, dst):\n"
        '    """Copy.\n'
        "\n"
        "    Args:\n"
        "        src: the file to read, which\n"
        "            may be large\n"
        "        dst: the file to write\n"
        '    """\n'
    )
    assert docstring_arg_issues(deeper) == []
    same_indent = (
        "def move(src, dst):\n"
        '    """Move.\n'
        "\n"
        "    Args:\n"
        "        src (str): the file to read\n"
        "        (it must exist)\n"
        "        target: not a parameter\n"
        '    """\n'
    )
    assert docstring_arg_issues(same_indent) == [
        "line 1: move documents unknown argument target",
        "line 1: move is missing documentation for dst",
    ]


def test_rule17_section_ends_at_line_not_indented_more_than_header():
    """Rule 17: or at a line indented no more than the 'Args:' line"""
    same_level = (
        "def load(path):\n"
        '    """Load.\n'
        "\n"
        "    Args:\n"
        "        path: the file\n"
        "    Raises:\n"
        "        OSError: when the file is missing\n"
        '    """\n'
    )
    assert docstring_arg_issues(same_level) == []
    less = (
        "def save(path):\n"
        '    """Save.\n'
        "\n"
        "        Args:\n"
        "            path: the file\n"
        "    mode: this line is indented less than the header\n"
        '    """\n'
    )
    assert docstring_arg_issues(less) == []


def test_rule19_keyword_only_names_are_signature_parameters():
    """Rule 19: keyword-only"""
    documented = (
        "def send(msg, *, retries):\n"
        '    """Send.\n'
        "\n"
        "    Args:\n"
        "        msg: the message\n"
        "        retries: how often to try\n"
        '    """\n'
    )
    assert docstring_arg_issues(documented) == []
    undocumented = (
        "def fetch(url, *, timeout):\n"
        '    """Fetch.\n'
        "\n"
        "    Args:\n"
        "        url: the address\n"
        '    """\n'
    )
    assert docstring_arg_issues(undocumented) == ["line 1: fetch is missing documentation for timeout"]


def test_rule20_star_args_name_is_a_signature_parameter():
    """Rule 20: *args"""
    undocumented = (
        "def total(start, *values):\n"
        '    """Total.\n'
        "\n"
        "    Args:\n"
        "        start: the first value\n"
        '    """\n'
    )
    assert docstring_arg_issues(undocumented) == ["line 1: total is missing documentation for values"]
    documented = (
        "def join(sep, *pieces):\n"
        '    """Join.\n'
        "\n"
        "    Args:\n"
        "        sep: the separator\n"
        "        pieces: the strings\n"
        '    """\n'
    )
    assert docstring_arg_issues(documented) == []


def test_rule21_star_star_kwargs_name_is_a_signature_parameter():
    """Rule 21: and **kwargs names"""
    undocumented = (
        "def build(name, **settings):\n"
        '    """Build.\n'
        "\n"
        "    Args:\n"
        "        name: the target\n"
        '    """\n'
    )
    assert docstring_arg_issues(undocumented) == ["line 1: build is missing documentation for settings"]
    documented = (
        "def configure(name, **flags):\n"
        '    """Configure.\n'
        "\n"
        "    Args:\n"
        "        name: the target\n"
        "        flags: the switches\n"
        '    """\n'
    )
    assert docstring_arg_issues(documented) == []


def test_rule23_cls_as_first_parameter_of_a_method_is_excluded():
    """Rule 23: and cls"""
    class_method = (
        "class Repo:\n"
        "    @classmethod\n"
        "    def load(cls, path):\n"
        '        """Load.\n'
        "\n"
        "        Args:\n"
        "            path: where to read\n"
        '        """\n'
    )
    assert docstring_arg_issues(class_method) == []
    plain_method = (
        "class Meta(type):\n"
        "    def register(cls, label):\n"
        '        """Register.\n'
        "\n"
        "        Args:\n"
        "            label: the name to use\n"
        '        """\n'
    )
    assert docstring_arg_issues(plain_method) == []


def test_rule25_underscore_names_are_not_signature_parameters():
    """Rule 25: and names that start with an underscore"""
    source = (
        "def walk(node, _depth=0, *, _seen=None):\n"
        '    """Walk.\n'
        "\n"
        "    Args:\n"
        "        node: the start\n"
        '    """\n'
    )
    assert docstring_arg_issues(source) == []


def test_rule27_unknown_name_is_reported_without_asterisks():
    """Rule 27: (asterisks removed)"""
    source = (
        "def render(template):\n"
        '    """Render.\n'
        "\n"
        "    Args:\n"
        "        template: the text\n"
        "        *filters: not a parameter\n"
        "        **context: not a parameter\n"
        '    """\n'
    )
    assert docstring_arg_issues(source) == [
        "line 1: render documents unknown argument filters",
        "line 1: render documents unknown argument context",
    ]


def test_rule30_each_group_keeps_the_source_order():
    """Rule 30: each group in source order of the names"""
    source = (
        "def crop(top, left, bottom):\n"
        '    """Crop.\n'
        "\n"
        "    Args:\n"
        "        width: not a parameter\n"
        "        depth: not a parameter\n"
        '    """\n'
    )
    assert docstring_arg_issues(source) == [
        "line 1: crop documents unknown argument width",
        "line 1: crop documents unknown argument depth",
        "line 1: crop is missing documentation for top",
        "line 1: crop is missing documentation for left",
        "line 1: crop is missing documentation for bottom",
    ]


def test_rule32_method_is_reported_with_the_class_name():
    """Rule 32: <func> is the qualified name (Class.method"""
    source = (
        "class Stack:\n"
        "    def push(self, item, count):\n"
        '        """Push.\n'
        "\n"
        "        Args:\n"
        "            item: the value\n"
        '        """\n'
    )
    assert docstring_arg_issues(source) == ["line 2: Stack.push is missing documentation for count"]


def test_rule36_bytes_source_raises_type_error():
    """Rule 36: non-str source raises TypeError"""
    with pytest.raises(TypeError):
        docstring_arg_issues(b"x = 1")
    with pytest.raises(TypeError):
        docstring_arg_issues(bytearray(b"def f(a):\n    pass\n"))
