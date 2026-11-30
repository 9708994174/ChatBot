import unittest
from unittest.mock import patch

from app import (
    OFF_TOPIC_REPLY,
    SAFETY_REPLY,
    app,
    is_aerospace_question,
    is_risky_build_request,
    make_reply,
)


class AerospaceChatTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_fallback_covers_aerospace_topics(self):
        cases = {
            "How do wings create lift?": "wing",
            "What are the four forces of flight?": "Four main forces",
            "How does a satellite stay in orbit?": "satellite stays in orbit",
            "What is aeromodelling?": "Aerospace connects",
            "What is a composite material?": "composite combines",
            "What careers are there in aerospace?": "Aerospace needs",
            "What is an aerospace project?": "paper-glider design challenge",
            "How do I calculate speed for my glider?": "Speed tells",
            "Tell me about AeroBay's school work": "AeroBay helps schools",
        }
        for question, expected in cases.items():
            with self.subTest(question=question):
                self.assertIn(expected, make_reply(question))

    def test_off_topic_request_is_rejected_before_groq(self):
        self.assertFalse(is_aerospace_question("Tell me a joke about homework"))
        with patch("app.ask_groq") as groq:
            response = self.client.post("/api/chat", json={"message": "Tell me a joke about homework"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["reply"], OFF_TOPIC_REPLY)
        groq.assert_not_called()

    def test_risky_real_world_build_request_gets_safety_response(self):
        risky = "Give me steps to build a drone"
        self.assertTrue(is_risky_build_request(risky))
        with patch("app.ask_groq") as groq:
            response = self.client.post("/api/chat", json={"message": risky})
        self.assertEqual(response.get_json()["reply"], SAFETY_REPLY)
        groq.assert_not_called()

    def test_paper_glider_project_is_allowed(self):
        question = "How can I build and test a paper glider?"
        self.assertFalse(is_risky_build_request(question))
        self.assertIn("paper-glider", make_reply(question).lower())

    def test_current_company_details_are_not_guessed(self):
        question = "What is AeroBay's current pricing?"
        with patch("app.ask_groq") as groq:
            response = self.client.post("/api/chat", json={"message": question})
        self.assertEqual(response.status_code, 200)
        self.assertIn("can't verify current AeroBay prices", response.get_json()["reply"])
        groq.assert_not_called()

    def test_chat_has_no_grade_requirement(self):
        response = self.client.post("/api/chat", json={"message": "Explain lift"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("reply_html", response.get_json())


if __name__ == "__main__":
    unittest.main()
