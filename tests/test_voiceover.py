import json, os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from voiceover import annotate, pipeline, engines
from voiceover.director_llm import parse_directions

RAW = open(os.path.join(os.path.dirname(__file__), "..", "what_if_100_pound_shoes_script.txt"), encoding="utf-8").read()
norm = lambda t: re.sub(r"\s+", " ", t).strip()


class T(unittest.TestCase):
    def test_headings_dropped_text_kept(self):
        sents = annotate.parse_script(RAW)
        joined = " ".join(s.text for s in sents)
        for h in ("Ball cart dead stop", "Locker 48", "WHAT IF YOU WORE"):
            self.assertNotIn(h, joined)
        body = [l.strip() for l in RAW.splitlines() if l.strip() and not annotate.is_heading(l) and not annotate.is_title(l)]
        self.assertEqual(norm(joined), norm(" ".join(body)))  # ни слова не потеряно

    def test_expressive_preserves_text_all_limits(self):
        for limit in (300, 800, 1200, 5000):
            sents, chunks = pipeline.prepare(RAW, "expressive", "heuristic", limit)
            self.assertEqual(annotate.strip_tags(" ".join(chunks)), norm(" ".join(s.text for s in sents)))
            self.assertTrue(all(len(c) < limit + 200 for c in chunks))

    def test_long_script(self):
        body = RAW.split("\n", 1)[1]  # без названия
        long = "\n".join([RAW] + [body] * 19)
        sents, chunks = pipeline.prepare(long, "expressive", "heuristic")
        self.assertGreater(len(chunks), 20)
        self.assertEqual(len(sents), 20 * len(annotate.parse_script(RAW)))

    def test_every_chunk_starts_with_direction_after_first(self):
        _, chunks = pipeline.prepare(RAW, "expressive", "heuristic", 400)
        for c in chunks[1:]:
            self.assertTrue(c.lstrip().startswith("["), c[:40])

    def test_emotions_vary(self):
        _, chunks = pipeline.prepare(RAW, "expressive", "heuristic")
        tags = set(re.findall(r"\[([^\]]+)\]", " ".join(chunks)))
        self.assertGreaterEqual(len(tags), 8)

    def test_russian_quoted_lines_are_not_headings(self):
        for l in ('«Основание?»', '«Вы? Что вам нужно?»', '"Why?"', 'Мебельная…'):
            self.assertFalse(annotate.is_heading(l), l)
        self.assertTrue(annotate.is_heading('Ball cart dead stop'))

    def test_caps_line_inside_story_is_voiced(self):
        raw = 'Titel der Geschichte\n\nEr las das Heft.\nDIE LETZTE WOCHE DER BRÜDER BLITZ.\nEnde.'
        self.assertIn('DIE LETZTE WOCHE DER BRÜDER BLITZ.', [x.text for x in annotate.parse_script(raw)])
        raw2 = 'WHAT IF YOU WORE SHOES?\n\nHello there.'
        self.assertEqual([x.text for x in annotate.parse_script(raw2)], ['Hello there.'])

    def test_plain_has_no_tags(self):
        _, chunks = pipeline.prepare(RAW, "plain")
        self.assertNotRegex(" ".join(chunks), r"[\[\]]")

    def test_verify_detects_tampering(self):
        sents = annotate.parse_script(RAW)
        with self.assertRaises(AssertionError):
            annotate.verify(sents, ["[x] hello"])

    def test_llm_parse_and_sanitize(self):
        d = parse_directions('x [{"i":0,"emotion":"[tense]<b>","pause_before":true},{"i":1,"emotion":""}] y', 2)
        self.assertEqual((d[0].emotion, d[0].pause_before, d[1].emotion), ("tenseb", True, ""))
        with self.assertRaises(ValueError):
            parse_directions('[{"i":0}]', 2)

    def test_llm_cannot_change_text(self):
        sents = annotate.parse_script(RAW)
        dirs = parse_directions(json.dumps([{"i": i, "emotion": "sad"} for i in range(len(sents))]), len(sents))
        chunks = annotate.chunk_units(annotate.render(sents, dirs))
        annotate.verify(sents, chunks)

    def test_model_fallback_on_402(self):
        e = engines.FishEngine(key="k")
        calls = []
        def fake(text, out, voice, model):
            calls.append(model); return "402" if model in ("drama-3", "s3-pro") else "200"
        e._post = fake
        self.assertEqual(e.synthesize("hi", "/dev/null", "v"), "s3-pro-free")
        self.assertEqual(calls, ["drama-3", "s3-pro", "s3-pro-free"])
        e.synthesize("again", "/dev/null", "v")
        self.assertEqual(calls[-1], "s3-pro-free")  # выбор запомнен

    def test_bad_model_rejected(self):
        with self.assertRaises(ValueError):
            engines.FishEngine(key="k", model="s3-prro")

    def test_engine_registry(self):
        class Dummy(engines.Engine): pass
        engines.register_engine("dummy", Dummy)
        self.assertIsInstance(engines.get_engine("dummy"), Dummy)
        with self.assertRaises(KeyError): engines.get_engine("nope")

    @unittest.skipUnless(os.environ.get("FISH_API_KEY"), "нужен FISH_API_KEY")
    def test_resolve_sawyer_live(self):
        self.assertEqual(engines.FishEngine().resolve_voice("Sawyer"), "fa4c9eb3dccc4806b382b40d61c6b10a")


if __name__ == "__main__":
    unittest.main()
