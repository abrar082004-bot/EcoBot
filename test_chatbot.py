"""
test_chatbot.py - automatic tests for EcoBot.

Run from the EcoBot folder with:
    python -m unittest -v
"""

import unittest

import chatbot
from app import app


class TestIntentRecognition(unittest.TestCase):
    """The 10 test questions from the assignment, plus extras."""

    CASES = [
        ("Hello", "greeting"),
        ("What is climate change?", "climate_change"),
        ("How can I save water?", "water_saving"),
        ("How can I reduce plastic?", "plastic"),
        ("What causes air pollution?", "air_pollution"),
        ("How can I save electricity?", "electricity"),
        ("What is recycling?", "recycling"),
        ("How can students protect nature?", "protect_environment"),
        ("What is the weather today?", "fallback"),
        ("Tell me a joke.", "fallback"),
        # extra checks
        ("How can I reduce plastic waste?", "plastic"),
        ("How can students protect the environment?", "protect_environment"),
        ("What is global warming?", "climate_change"),
        ("hi, what is recycling", "recycling"),
        ("HELLO!!!", "greeting"),
        ("What is water pollution?", "water_pollution"),
        ("Why are trees important?", "trees"),
        ("Give me an eco tip", "tips"),
        ("What can you do?", "about_bot"),
        ("thanks a lot", "thanks"),
        ("bye", "goodbye"),
        ("start over", "restart"),
    ]

    def test_expected_intents(self):
        for question, expected in self.CASES:
            with self.subTest(question=question):
                result = chatbot.get_response(question)
                self.assertEqual(result["intent"], expected)
                self.assertTrue(result["reply"])

    def test_fallback_text(self):
        reply = chatbot.get_response("What is the weather today?")["reply"]
        self.assertIn("I'm sorry, I couldn't understand your question.", reply)
        self.assertIn("climate change", reply)


class TestRobustness(unittest.TestCase):
    """EcoBot must never crash on unexpected input."""

    def test_odd_inputs(self):
        odd = [None, 123, [], {}, "", "   ", "?!?!", "😀😀", "<script>alert(1)</script>",
               "a" * 10000, "नमस्ते", "\n\t", "SELECT * FROM users;"]
        for value in odd:
            with self.subTest(value=repr(value)[:30]):
                result = chatbot.get_response(value)
                self.assertIn("reply", result)
                self.assertIn("suggestions", result)

    def test_variants_do_not_repeat_back_to_back(self):
        previous = None
        for _ in range(20):
            reply = chatbot.get_response("What is climate change?")["reply"]
            self.assertNotEqual(reply, previous)
            previous = reply

    def test_every_followup_gets_a_real_answer(self):
        for name, data in chatbot.INTENTS.items():
            for question in data["followups"]:
                if question == "Start over":
                    continue
                with self.subTest(intent=name, question=question):
                    self.assertNotEqual(chatbot.get_response(question)["intent"], "fallback")

    def test_quick_buttons_questions(self):
        questions = {
            "What is climate change?": "climate_change",
            "How can I save water?": "water_saving",
            "How can I reduce plastic waste?": "plastic",
            "What causes air pollution?": "air_pollution",
            "What is recycling?": "recycling",
            "How can I save electricity?": "electricity",
        }
        for question, expected in questions.items():
            with self.subTest(question=question):
                self.assertEqual(chatbot.get_response(question)["intent"], expected)


class TestFlaskApp(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"EcoBot", response.data)

    def test_static_files(self):
        for path in ("/static/style.css", "/static/script.js", "/static/images/logo.svg"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                response.close()

    def test_welcome(self):
        data = self.client.get("/welcome").get_json()
        self.assertIn("EcoBot", data["reply"])
        self.assertTrue(data["suggestions"])

    def test_chat_ok(self):
        response = self.client.post("/chat", json={"message": "How can I save water?"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["intent"], "water_saving")

    def test_chat_validation(self):
        bad_requests = [
            {"json": {"message": ""}},
            {"json": {"message": "   "}},
            {"json": {"message": 42}},
            {"json": {"other": "x"}},
            {"json": ["not", "a", "dict"]},
            {"data": "not json", "content_type": "text/plain"},
            {"json": {"message": "x" * 501}},
        ]
        for kwargs in bad_requests:
            with self.subTest(request=str(kwargs)[:40]):
                response = self.client.post("/chat", **kwargs)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.get_json())

    def test_get_on_chat_is_not_allowed(self):
        self.assertEqual(self.client.get("/chat").status_code, 405)


if __name__ == "__main__":
    unittest.main()
