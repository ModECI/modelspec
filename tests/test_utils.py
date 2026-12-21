from modelspec.utils import evaluate
from modelspec.utils import _val_info
from modelspec.utils import parse_list_like

import numpy as np


try:
    import unittest2 as unittest
except ImportError:
    import unittest


class TestUtils(unittest.TestCase):
    def test_evaluate(self):
        assert evaluate("33") == 33.0
        assert evaluate("33") == 33
        assert evaluate(33) == 33
        params = {"p": 33}
        assert evaluate("p+p", params, verbose=True) == 66

        print("======")
        assert type(evaluate("33")) is int
        assert type(evaluate("33", cast_to_int=True)) is int
        assert type(evaluate("33.0")) is float
        assert type(evaluate("33.0", cast_to_int=True)) is int

        assert type(evaluate("33.1")) is float
        assert type(evaluate("33.1a", verbose=True)) is str

        assert type(evaluate("a")) is str

        import random

        rng = random.Random(1234)

        # print('random: %s'%evaluate('1*random()',rng=rng))
        assert evaluate("1*random()", rng=rng) == 0.9664535356921388

        assert evaluate("math.sin(math.pi/2)", verbose=True) == 1

        assert evaluate([1, 2, 3], verbose=True)[2] == 3

        params = {"a": np.array([0, 1, 0]), "b": np.array([1, 1, 3])}

        assert evaluate("a+b", params, verbose=True)[2] == 3

        params = {"a1": np.array([1]), "b": np.array([1, 1, 3])}

        a1_b = evaluate("a1+b", params, verbose=True)
        assert a1_b[2] == 4

        params = {"A": np.ones([2, 2]), "B": np.ones([2, 2])}

        AplusB = evaluate("A+B", params, verbose=True)
        assert AplusB[0, 0] == 2
        assert AplusB.shape == (2, 2)

        AtimesB = evaluate("A*B", params, verbose=True)
        assert AtimesB[0, 0] == 1
        assert AtimesB.shape == (2, 2)

        assert evaluate("math.sin(1)", verbose=True) == 0.8414709848078965
        assert evaluate("math.exp(1)+1", verbose=True) == 3.718281828459045

        params = {"v": -0.070, "v_offset": -0.050, "MVOLT": 0.001}

        assert (
            evaluate(
                "math.exp((13 - (v / MVOLT) + v_offset) / 4.0)", params, verbose=True
            )
            == 1014335951.1351416
        )

        params = {"x": 1}
        params = {"x": np.array([1, 2])}
        ee = evaluate("numpy.exp(x)+x", params, verbose=True)
        assert ee[0] == 3.718281828459045

    def test_val_info_tuple(self):
        print(_val_info((1, 2)))
        print(_val_info((("test", 1), 2)))
        print(_val_info((("test", object()), 2)))

    def test_expression_security(self):
        params = {"w": 3, "__builtins__": {"__import__": __import__}}
        assert evaluate("2*w", params) == 6
        assert evaluate("max(abs(-2), w)", params) == 3
        assert evaluate("numpy.sqrt(w + 1)", params) == 2
        assert evaluate("int('3') + float(w) + len([1, 2])", params) == 8
        assert evaluate("w in [1, 3] and w is not None", params)
        assert evaluate("w << 1", params) == 6
        assert evaluate("max + w", {"max": 5, "w": 1}) == 6
        assert evaluate("max(w, 2)", {"max": 5, "w": 1}) == "max(w, 2)"
        assert evaluate("max(w, 2)", {"max": __import__, "w": 1}) == "max(w, 2)"
        assert "__import__" in params["__builtins__"]

        for expression in (
            "__import__('os').getcwd()",
            "(1).__class__",
            "(lambda: 1)()",
            "(x := 1)",
            "open('test')",
            "numpy.load('test')",
            "numpy.ctypeslib.load_library('test', '.')",
            "numpy.sin.__globals__",
            "[x for x in [1]]",
            "w.real",
        ):
            with self.subTest(expression=expression):
                with self.assertRaises(ValueError):
                    evaluate(expression, params)

    def test_parse_list_like(self):
        assert parse_list_like("3") == [3]
        assert parse_list_like("2.5") == [2.5]
        assert parse_list_like("[1, [2, 3]]") == [1, [2, 3]]
        for expression in ("[__import__('os').getcwd()]", "[1] + [2]"):
            with self.subTest(expression=expression):
                with self.assertRaises((ValueError, SyntaxError)):
                    parse_list_like(expression)


if __name__ == "__main__":
    tu = TestUtils()
    tu.test_evaluate()
