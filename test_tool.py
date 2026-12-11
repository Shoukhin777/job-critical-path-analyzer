# Created and owned by Shoukhin.
import unittest
from tool import analyze
def j(i,d,p=None):return {"id":i,"duration":d,"depends":p or []}
class Tests(unittest.TestCase):
    def test_diamond(self):
        r=analyze([j("a",3),j("b",5,["a"]),j("c",2,["a"]),j("d",1,["b","c"])])
        self.assertEqual(r["minimum_duration"],9)
        self.assertEqual(r["critical_path"],["a","b","d"])
        self.assertEqual({x["id"]:x["slack"] for x in r["jobs"]},{"a":0,"b":0,"c":3,"d":0})
    def test_disconnected(self):
        r=analyze([j("a",3),j("b",10)])
        self.assertEqual(r["jobs"][0]["slack"],7)
        self.assertEqual(r["critical_path"],["b"])
    def test_ties(self):
        rows=[j("b",2),j("a",2),j("c",1,["b","a"])]
        self.assertEqual(analyze(rows),analyze(rows[::-1]))
        self.assertEqual(analyze(rows)["critical_path"],["a","c"])
    def test_zero_duration(self):
        self.assertEqual(analyze([j("a",2),j("b",0,["a"])])["critical_path"],["a","b"])
    def test_empty(self):
        self.assertEqual(analyze([]),{"minimum_duration":0,"critical_path":[],"jobs":[]})
    def test_cycle(self):
        with self.assertRaises(ValueError):analyze([j("a",1,["b"]),j("b",1,["a"])])
    def test_invalid(self):
        for rows in ([j("a",1,["missing"])],[j("a",True)],[j("a",-1)],[j("a",1)]*2,[j("a",1,["a"])],[j("a",1,["b","b"]),j("b",1)]):
            with self.assertRaises(ValueError):analyze(rows)
    def test_constraints(self):
        jobs=[j("a",4),j("b",1,["a"]),j("c",7,["a"]),j("d",2,["b"]),j("e",0,["c","d"])]
        r=analyze(jobs);by={x["id"]:x for x in r["jobs"]}
        for x in jobs:
            y=by[x["id"]];self.assertGreaterEqual(y["slack"],0)
            for p in x["depends"]:
                self.assertGreaterEqual(y["earliest_start"],by[p]["earliest_finish"])
                self.assertGreaterEqual(y["latest_start"],by[p]["latest_finish"])
        self.assertEqual(sum(by[x]["duration"] for x in r["critical_path"]),r["minimum_duration"])
