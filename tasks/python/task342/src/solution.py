import ast

_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _flatten(node: ast.BoolOp, ops: list, leaves: list) -> None:
    """Operators of a boolean expression in left to right order, ignoring grouping."""
    for index, value in enumerate(node.values):
        if isinstance(value, ast.BoolOp):
            _flatten(value, ops, leaves)
        else:
            leaves.append(value)
        if index < len(node.values) - 1:
            ops.append(type(node.op))


def _bool_ops(node: ast.expr) -> int:
    score = 0
    stack = [node]
    while stack:
        n = stack.pop()
        if isinstance(n, ast.BoolOp):
            ops: list = []
            leaves: list = []
            _flatten(n, ops, leaves)
            score += 1 + sum(1 for a, b in zip(ops, ops[1:]) if a is not b)
            stack.extend(leaves)
        else:
            stack.extend(ast.iter_child_nodes(n))
    return score


def _expr_score(node: ast.AST, own_name: str) -> int:
    score = 0
    for child in ast.walk(node):
        if isinstance(child, ast.Call) and isinstance(child.func, ast.Name) and child.func.id == own_name:
            score += 1
    return score


def _stmt_exprs(stmt: ast.stmt):
    """Expressions directly attached to a statement (not its child blocks)."""
    for field, value in ast.iter_fields(stmt):
        if field in ("body", "orelse", "finalbody", "handlers"):
            continue
        if isinstance(value, ast.expr):
            yield value
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, ast.expr):
                    yield item
                elif isinstance(item, ast.withitem):
                    yield item.context_expr


def _block(body: list, level: int, own_name: str) -> int:
    score = 0
    for stmt in body:
        for expr in _stmt_exprs(stmt):
            score += _bool_ops(expr) + _expr_score(expr, own_name)
        if isinstance(stmt, ast.If):
            score += 1 + level + _block(stmt.body, level + 1, own_name)
            orelse = stmt.orelse
            while len(orelse) == 1 and isinstance(orelse[0], ast.If):
                elif_node = orelse[0]
                for expr in _stmt_exprs(elif_node):
                    score += _bool_ops(expr) + _expr_score(expr, own_name)
                score += 1 + _block(elif_node.body, level + 1, own_name)
                orelse = elif_node.orelse
            if orelse:
                score += 1 + _block(orelse, level + 1, own_name)
        elif isinstance(stmt, (ast.For, ast.AsyncFor, ast.While)):
            score += 1 + level + _block(stmt.body, level + 1, own_name) + _block(stmt.orelse, level + 1, own_name)
        elif isinstance(stmt, (ast.Try, getattr(ast, "TryStar", ast.Try))):
            score += 1 + level + _block(stmt.body, level + 1, own_name)
            for handler in stmt.handlers:
                score += 1 + _block(handler.body, level + 1, own_name)
            score += _block(stmt.orelse, level + 1, own_name) + _block(stmt.finalbody, level + 1, own_name)
        elif isinstance(stmt, (ast.With, ast.AsyncWith)):
            score += _block(stmt.body, level + 1, own_name)
        elif isinstance(stmt, _FUNCS + (ast.ClassDef,)):
            score += 1 + level + _block(stmt.body, level + 1, own_name)
    return score


def cognitive_complexity(source: str) -> dict:
    if not isinstance(source, str):
        raise TypeError("source must be a str")
    tree = ast.parse(source)
    scores = {}
    for node in tree.body:
        if isinstance(node, _FUNCS):
            scores[node.name] = _block(node.body, 0, node.name)
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, _FUNCS):
                    scores[f"{node.name}.{item.name}"] = _block(item.body, 0, item.name)
    return scores


def functions_over(source: str, limit: int) -> list:
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise ValueError("limit must be a non-negative int")
    return sorted(name for name, score in cognitive_complexity(source).items() if score > limit)
