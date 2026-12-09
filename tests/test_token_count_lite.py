import contextlib, io, json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import token_count_lite as t


class FakeEnc:
    def encode(self, text, disallowed_special=()):
        return text.split()


class T(unittest.TestCase):
    def test_estimate(self):
        self.assertEqual(t.estimate(""), 0)
        self.assertEqual(t.estimate("a"), 1)
        self.assertEqual(t.estimate("x" * 400), 100)

    def test_exact_with_encoder(self):
        self.assertEqual(t.count("one two three", enc=FakeEnc()), (3, True))

    def test_cli_files_limit_price(self):
        d = tempfile.mkdtemp(); a = os.path.join(d, "a.txt"); b = os.path.join(d, "b.txt")
        open(a, "w").write("x" * 40); open(b, "w").write("y" * 4000)
        t._encoder = lambda name: None  # force estimate mode so the test is the same everywhere
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = t.main([a, b, "--limit", "500", "--price-per-million", "2", "--json"])
        out = json.loads(buf.getvalue())
        self.assertEqual(rc, 1)
        self.assertEqual(out["total_tokens"], 1010)
        self.assertTrue(out["items"][1]["over_limit"])
        self.assertAlmostEqual(out["items"][1]["cost_usd"], 0.002)

    def test_missing_file_and_text(self):
        t._encoder = lambda name: None
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(t.main(["/no/file.txt", "--text", "hi"]), 1)
            self.assertEqual(t.main(["--text", "hello there"]), 0)
            with self.assertRaises(SystemExit):
                t.main(["--text", "x", "--limit", "0"])


if __name__ == "__main__":
    unittest.main()
