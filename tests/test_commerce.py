import unittest
from commerce import run_tool, ai_prompt

class CommerceTests(unittest.TestCase):
    def test_margin(self):
        self.assertIn("Net contribution: 20.53", run_tool("margin", dict(price=49,cost=12,shipping=5,fee=3,ads=10)))
    def test_negative_margin(self):
        self.assertIn("Net contribution: -5.00", run_tool("margin", dict(price=10,cost=15)))
    def test_invalid_numbers(self):
        for value in ["NaN","Infinity",-1,"abc",0]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                run_tool("margin", {"price":value})
    def test_fee(self):
        with self.assertRaises(ValueError): run_tool("margin", {"price":100,"fee":101})
    def test_text_tools(self):
        for tool in ["copy","seo","audit","social"]:
            with self.subTest(tool=tool):
                self.assertIn("Reading lamp", run_tool(tool, {"name":"Reading lamp","details":"USB rechargeable"}))
    def test_missing_name(self):
        with self.assertRaises(ValueError): run_tool("copy", {})
    def test_unknown_tool(self):
        with self.assertRaises(ValueError): run_tool("unknown", {})
    def test_invalid_payload(self):
        with self.assertRaises(ValueError): run_tool("copy", [])
    def test_ai_prompt(self):
        self.assertIn("Never invent", ai_prompt("copy", {"name":"Lamp"}))
        with self.assertRaises(ValueError): ai_prompt("margin", {})
