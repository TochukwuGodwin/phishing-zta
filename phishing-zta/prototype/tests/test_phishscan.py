import os, unittest
from prototype.phishscan.indicators import levenshtein, similarity, registrable, brand_check, extract
from prototype.phishscan.parse import parse_eml, refang
from prototype.phishscan.scoring import risk, flag, baseline_dmarc_fail
from prototype.phishscan.evaluate import metrics
from prototype.phishscan.zta_sim import simulate, Params

DEMO = os.path.join(os.path.dirname(__file__), "..", "..", "data", "samples", "demo")
def msg(folder, name): return parse_eml(os.path.join(DEMO, folder, name + ".eml"))

class Basics(unittest.TestCase):
    def test_levenshtein(self):
        self.assertEqual(levenshtein("micr0soft", "microsoft"), 1)
        self.assertEqual(levenshtein("", "abc"), 3)
        self.assertAlmostEqual(similarity("micr0soft", "microsoft"), 1 - 1 / 9)
    def test_registrable(self):
        self.assertEqual(registrable("login.micr0soft.example"), "micr0soft.example")
        self.assertEqual(registrable("a.b.shop.co.uk"), "shop.co.uk")
    def test_refang(self):
        self.assertEqual(refang("hxxps://a[.]example/x"), "https://a.example/x")
    def test_brand(self):
        self.assertEqual(brand_check("Microsoft", "x@microsoft.com")[:2], (False, False))
        self.assertTrue(brand_check("Microsoft", "x@micr0soft.example")[1])
        self.assertTrue(brand_check("PayPal Support", "x@random.example")[0])

class Indicators(unittest.TestCase):
    def test_lookalike_and_mismatch(self):
        i = extract(msg("phishing", "P01"))
        for k in ("lookalike_domain", "link_text_mismatch", "dmarc_fail", "urgency", "new_domain"): self.assertTrue(i[k], k)
    def test_legitimate_brand_is_clean(self):
        i = extract(msg("legitimate", "L12"))
        self.assertFalse(i["lookalike_domain"]); self.assertFalse(i["sender_mismatch"])
    def test_ip_host_and_shortener(self):
        self.assertTrue(extract(msg("phishing", "P06"))["ip_host"]); self.assertTrue(extract(msg("phishing", "P05"))["url_shortener"])
    def test_reply_to_and_attachment(self):
        self.assertTrue(extract(msg("phishing", "P04"))["reply_to_mismatch"])
        self.assertTrue(extract(msg("phishing", "P07"))["risky_attachment"])
        self.assertTrue(extract(msg("phishing", "P09"))["risky_attachment"])

class Scoring(unittest.TestCase):
    def test_score_bounds(self):
        self.assertEqual(risk({}), 0.0)
        self.assertEqual(risk({k: True for k in ("lookalike_domain", "link_text_mismatch", "sender_mismatch")}), 1.0)
    def test_baseline_misses_authenticated_phish(self):
        i = extract(msg("phishing", "P03"))
        self.assertFalse(baseline_dmarc_fail(i)); self.assertTrue(flag(i))
    def test_known_hard_case_is_missed(self):
        self.assertFalse(flag(extract(msg("phishing", "P12"))))   # lateral phishing from a legitimate account
    def test_metrics(self):
        m = metrics([True, True, False, False], [True, False, True, False])
        self.assertEqual((m["TP"], m["FP"], m["FN"], m["TN"]), (1, 1, 1, 1)); self.assertEqual(m["f1"], 0.5)

class Simulation(unittest.TestCase):
    def test_ordering(self):
        p = Params(); a = simulate("A: no controls", p, runs=100, seed=1); b = simulate("B: phishing-resistant MFA only", p, runs=100, seed=1)
        c = simulate("C: MFA + Zero Trust containment", p, runs=100, seed=1)
        self.assertGreater(a["mean_compromised_24h"], b["mean_compromised_24h"])
        self.assertLessEqual(c["mean_compromised_24h"], b["mean_compromised_24h"] + 0.3)
        self.assertEqual(c["share_runs_contained"], 1.0)
    def test_reproducible(self):
        p = Params(); self.assertEqual(simulate("A: no controls", p, runs=20, seed=3), simulate("A: no controls", p, runs=20, seed=3))

import tempfile, shutil
from prototype.prepare_real_samples import prepare
class RealData(unittest.TestCase):
    def test_bad_charset_does_not_crash(self):
        raw = b"From: A <a@x.example>\nSubject: t\nMIME-Version: 1.0\nContent-Type: text/plain; charset=x-unknown\nContent-Transfer-Encoding: 8bit\n\nCaf\xe9 please sign in\n"
        d = tempfile.mkdtemp(); p = os.path.join(d, "m.eml"); open(p, "wb").write(raw)
        self.assertIn("sign in", parse_eml(p)["body"]); shutil.rmtree(d)
    def test_prepare_samples(self):
        d = tempfile.mkdtemp(); n = prepare(os.path.join(DEMO, "phishing"), os.path.join(DEMO, "legitimate"), d, n=5, seed=2)
        self.assertEqual(n, (5, 5)); self.assertEqual(len(os.listdir(os.path.join(d, "phishing"))), 5); shutil.rmtree(d)

if __name__ == "__main__": unittest.main()
