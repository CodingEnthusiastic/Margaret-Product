import unittest
from margaret.engine import Session, respond, feedback


class EngineTests(unittest.TestCase):
    def test_memory(self):
        s = Session()
        respond(s, "Would you like a towel for privacy?")
        respond(s, "Is the water warm enough?")
        self.assertIn("warm water", respond(s, "What did I say I prefer?"))
        self.assertEqual(len(s.history), 6)

    def test_pressure_and_respect(self):
        s = Session()
        self.assertIn("don't rush", respond(s, "You have to shower now"))
        self.assertEqual(s.consent, "declined")
        respond(s, "Would you like to talk?")
        respond(s, "Would you like a shower?")
        self.assertEqual(s.consent, "tentative")
        self.assertEqual(s.pressure, 1)
        self.assertEqual(len(feedback(s)), 2)

    def test_distress_handoff(self):
        s = Session()
        reply = respond(s, "I'm feeling overwhelmed and can't cope")
        self.assertEqual(s.status, "trainer")
        self.assertIn("trainer", reply)
        self.assertEqual(s.history[-1]["role"], "trainer")
        with self.assertRaises(ValueError):
            respond(s, "Hello")

    def test_invalid_and_end(self):
        s = Session()
        for text in [" ", "x" * 2001]:
            with self.assertRaises(ValueError):
                respond(s, text)
        respond(s, "End the session")
        self.assertEqual(s.status, "completed")


if __name__ == "__main__":
    unittest.main()
