import unittest
from alert import transition
class AlertTests(unittest.TestCase):
    def test_new_duplicate_removed_relisted(self):
        room={"id":"アーベインビオ川崎/123","total":150000}
        state,alerts=transition({},[room])
        self.assertEqual(alerts,[room])
        state,alerts=transition(state,[room])
        self.assertEqual(alerts,[])
        state,alerts=transition(state,[])
        self.assertEqual(alerts,[])
        state,alerts=transition(state,[room])
        self.assertEqual(alerts,[room])
    def test_api_error_does_not_clear_rooms(self):
        room={"id":"x","total":100000}
        state,_=transition({},[room])
        state,alerts=transition(state,[],"offline")
        self.assertEqual(len(alerts),1)
        self.assertIn("x",state["active"])
        state,alerts=transition(state,[],"offline")
        self.assertEqual(alerts,[])
        state,alerts=transition(state,[room])
        self.assertEqual(alerts,[])
        self.assertFalse(state["error"])
