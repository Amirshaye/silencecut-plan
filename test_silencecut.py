import unittest
from silencecut import parse_log, plan, to_ms

class TestSilenceCut(unittest.TestCase):
    def test_decimal_rounding(self):
        self.assertEqual(to_ms("0.1235"), 124)
    def test_invalid_time(self):
        for value in ("-1", "NaN", "Infinity", "not-a-number"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                to_ms(value)
    def test_parse(self):
        text = "[silencedetect @ 0x123] silence_start: 1.1\n[silencedetect @ 0x123] silence_end: 2.5 | silence_duration: 1.4"
        self.assertEqual(parse_log(text, 3000), [(1100,2500)])
    def test_open_tail(self):
        self.assertEqual(parse_log("silence_start: 1.2", 3000), [(1200,3000)])
    def test_orphan_end(self):
        with self.assertRaises(ValueError):
            parse_log("silence_end: 2", 3000)
    def test_duplicate_start(self):
        with self.assertRaises(ValueError):
            parse_log("silence_start: 1\nsilence_start: 2", 3000)
    def test_channel_specific(self):
        with self.assertRaises(ValueError):
            parse_log("channel: 0 | silence_start: 1", 3000)
    def test_out_of_range(self):
        with self.assertRaises(ValueError):
            parse_log("silence_start: 5", 3000)
    def test_no_cuts(self):
        result = plan(1000, [])
        self.assertEqual(result["output_duration_ms"], 1000)
        self.assertEqual(result["keeps"], [{"source_in_ms":0,"source_out_ms":1000,"output_in_ms":0,"output_out_ms":1000}])
    def test_padding_and_mapping(self):
        result = plan(5000, [(1000, 3000)], padding=100)
        self.assertEqual(result["cuts"], [{"source_in_ms":1100,"source_out_ms":2900}])
        self.assertEqual(result["output_duration_ms"],3200)
        self.assertEqual(result["keeps"][-1]["output_in_ms"],1100)
    def test_merge(self):
        self.assertEqual(plan(5000, [(1000,2000),(1500,3000)], padding=0)["removed_duration_ms"],2000)
    def test_short_cut(self):
        self.assertEqual(plan(5000, [(1000,1200)],padding=100)["cuts"],[])
    def test_edge_and_full_silence(self):
        self.assertEqual(plan(3000, [(0,1000),(2500,3000)],padding=100)["removed_duration_ms"],1300)
        self.assertEqual(plan(3000, [(0,3000)])["keeps"],[])
    def test_partition_invariant(self):
        r=plan(10000,[(0,1000),(2000,3000),(4500,6000),(8000,10000)])
        self.assertEqual(r["output_duration_ms"]+r["removed_duration_ms"],10000)
        source=sum(x["source_out_ms"]-x["source_in_ms"] for x in r["keeps"])
        self.assertEqual(source,r["output_duration_ms"])
