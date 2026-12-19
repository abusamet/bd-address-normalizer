# SPDX-License-Identifier: MIT
import unittest

from bd_address_normalizer import (
    DISTRICTS,
    analyze_address,
    analyze_batch,
    batch_csv,
    normalize_phone,
    summarize,
)

GOOD = ("Flat 4B, House 12, Road 5, Sector 10, Uttara, Dhaka 1230, "
        "near Uttara High School, phone 01712345678")


class TestPhone(unittest.TestCase):
    def test_local(self):
        self.assertEqual(normalize_phone("01712345678"), "+8801712345678")

    def test_international(self):
        self.assertEqual(normalize_phone("+880 1712-345678"), "+8801712345678")

    def test_bangla_digits(self):
        self.assertEqual(normalize_phone("০১৭১২৩৪৫৬৭৮"), "+8801712345678")

    def test_invalid_prefix(self):
        self.assertIsNone(normalize_phone("01212345678"))

    def test_too_short(self):
        self.assertIsNone(normalize_phone("017123"))


class TestDistricts(unittest.TestCase):
    def test_64_districts(self):
        self.assertEqual(len(DISTRICTS), 64)

    def test_old_spelling_chittagong(self):
        r = analyze_address("House 1, Road 2, Patiya, Chittagong, "
                            "near bazar, 01812345678")
        self.assertEqual(r.district, "Chattogram")
        self.assertEqual(r.division, "Chattogram")

    def test_old_spelling_comilla(self):
        r = analyze_address("House 1, Road 2, Daudkandi, Comilla, "
                            "near bazar, 01812345678")
        self.assertEqual(r.district, "Cumilla")

    def test_bangla_script(self):
        r = analyze_address("বাসা ৭, রোড ৩, ধানমন্ডি, ঢাকা, "
                            "ফোন 01912345678, মসজিদের পাশে")
        self.assertEqual(r.district, "Dhaka")
        self.assertEqual(r.phone, "+8801912345678")
        self.assertEqual(r.house, "7")
        self.assertEqual(r.road, "3")


class TestScoring(unittest.TestCase):
    def test_good_address_ready(self):
        r = analyze_address(GOOD)
        self.assertEqual(r.grade, "courier_ready")
        self.assertGreaterEqual(r.score, 80)
        self.assertEqual(r.district, "Dhaka")
        self.assertEqual(r.postal_code, "1230")
        self.assertEqual(r.flat, "4B")
        self.assertEqual(r.sector, "10")

    def test_inferred_district(self):
        r = analyze_address("House 9, Road 1, Tongi, near station, "
                            "01612345678")
        self.assertEqual(r.district, "Gazipur")
        self.assertEqual(r.district_source, "inferred_from_place")

    def test_ambiguous_kaliganj(self):
        r = analyze_address("Kaliganj bazar er pashe, phone 01812345678")
        self.assertIsNone(r.district)
        codes = [i["code"] for i in r.issues]
        self.assertIn("ambiguous_place", codes)
        self.assertEqual(len(r.place_candidates), 4)
        self.assertTrue(any("Which district" in q for q in r.questions_en))
        self.assertTrue(r.questions_bn)

    def test_ambiguous_resolved_by_stated_district(self):
        r = analyze_address("House 2, Road 1, Kaliganj, Satkhira, "
                            "near school, 01812345678")
        self.assertEqual(r.district, "Satkhira")
        codes = [i["code"] for i in r.issues]
        self.assertNotIn("ambiguous_place", codes)
        self.assertNotIn("place_district_mismatch", codes)

    def test_mismatch(self):
        r = analyze_address("House 3, Road 2, Savar, Gazipur, "
                            "phone 01612345678")
        codes = [i["code"] for i in r.issues]
        self.assertIn("place_district_mismatch", codes)
        self.assertNotEqual(r.grade, "courier_ready")

    def test_short_address_not_ready(self):
        r = analyze_address("Mirpur, Dhaka")
        self.assertEqual(r.grade, "not_ready")
        codes = [i["code"] for i in r.issues]
        self.assertIn("missing_phone", codes)
        self.assertIn("missing_house_road", codes)

    def test_missing_district(self):
        r = analyze_address("House 5, Road 9, near big mosque, 01512345678")
        codes = [i["code"] for i in r.issues]
        self.assertIn("missing_district", codes)
        self.assertIsNone(r.district)

    def test_vague_directions(self):
        r = analyze_address("House 5, Road 9, Uttara, Dhaka, ask anyone, "
                            "01512345678")
        codes = [i["code"] for i in r.issues]
        self.assertIn("vague_directions", codes)

    def test_house_number_not_postal(self):
        r = analyze_address("House 1234, Road 5, Uttara, Dhaka, "
                            "near school, 01712345678")
        self.assertIsNone(r.postal_code)

    def test_normalized_contains_parts(self):
        r = analyze_address(GOOD)
        self.assertIn("Uttara", r.normalized)
        self.assertIn("Dhaka", r.normalized)
        self.assertIn("1230", r.normalized)

    def test_empty(self):
        r = analyze_address("")
        self.assertEqual(r.grade, "not_ready")
        self.assertEqual(r.score, 0)


class TestBatch(unittest.TestCase):
    def test_batch_rows(self):
        rows = analyze_batch([
            {"id": "1", "address": GOOD},
            {"id": "2", "address": "Mirpur, Dhaka"},
        ])
        self.assertEqual(rows[0]["grade"], "courier_ready")
        self.assertEqual(rows[1]["grade"], "not_ready")
        self.assertIn("missing_phone", rows[1]["issues"])

    def test_batch_csv(self):
        out = batch_csv(f"id,address\n1,\"{GOOD}\"\n")
        self.assertIn("courier_ready", out)
        self.assertIn("normalized_address", out)

    def test_batch_csv_missing_column(self):
        with self.assertRaises(ValueError):
            batch_csv("id,addr\n1,x\n")

    def test_summarize_en_bn(self):
        results = [analyze_address(GOOD), analyze_address("Mirpur, Dhaka")]
        self.assertIn("Courier-ready: 1", summarize(results, "en"))
        self.assertIn("কুরিয়ার-প্রস্তুত: 1", summarize(results, "bn"))


if __name__ == "__main__":
    unittest.main()
