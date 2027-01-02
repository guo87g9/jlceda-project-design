"""Offline examples and rejection tests, no EDA connection needed."""
import json
import unittest
from pathlib import Path
from draft import draft


def sample(key):
    return json.loads((Path(__file__).resolve().parents[1]/"examples"/(key+".json")).read_text("utf8"))


class DraftTests(unittest.TestCase):
    def test_sheet(self):
        r=draft(sample("schematic"))
        self.assertTrue(r["preflight"]["geometry_ok"])
        self.assertEqual(len(r["wires"]),3)
        self.assertEqual(len(r["terminals"]),6)

    def test_pin(self):
        s=sample("schematic")
        s["parts"][1]["pins"]["1"][0]=2
        with self.assertRaises(ValueError):
            draft(s)

    def test_placement(self):
        a,b,c=draft(sample("place"))["parts"]
        self.assertEqual(a["at"],(14,10))
        self.assertNotEqual(b["at"],c["at"])

    def test_overlap(self):
        s=sample("place")
        s["parts"][1]["at"]=[14,10]
        with self.assertRaises(ValueError):
            draft(s)

    def test_route(self):
        r=draft(sample("route"))
        self.assertGreater(max(y for x,y in r["wires"][0]["points"]),15)

    def test_barrier(self):
        with self.assertRaises(ValueError):
            draft(dict(sample("route"),blocks=[[15,0,22,29]]))

    def test_bga(self):
        r=draft(sample("bga"))
        self.assertEqual([b["via"] for b in r["fanout"]],[(14,14),(38,14),(14,38),(38,38)])

    def test_via(self):
        with self.assertRaises(ValueError):
            draft(dict(sample("bga"),blocks=[[14,14,14,14]]))

    def test_pair(self):
        for a,b in [([6,10],[76,35]),([76,35],[6,10]),([6,20],[76,20])]:
            p,n=draft(dict(sample("pair"),start=a,end=b))["tracks"]
            self.assertAlmostEqual(p["length"],n["length"])
            self.assertEqual(n["points"][-1],(b[0],b[1]+8))

    def test_spacing(self):
        with self.assertRaises(ValueError):
            draft(dict(sample("pair"),pitch=4))

    def test_pair_obstacle(self):
        with self.assertRaises(ValueError):
            draft(dict(sample("pair"),blocks=[[10,18,10,18]]))


if __name__=="__main__":
    unittest.main()
