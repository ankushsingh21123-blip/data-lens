import json
from django.test import TestCase, Client
from . import stats

CSV = "a,b\n1,2\n2,4\n3,6\n4,8\n5,10\n"

class StatsTests(TestCase):
    def test_mean_median(self):
        self.assertEqual(stats.mean([1, 2, 3, 4]), 2.5)
        self.assertEqual(stats.median([1, 3, 2]), 2)
        self.assertEqual(stats.median([1, 2, 3, 4]), 2.5)

    def test_std_and_variance(self):
        self.assertAlmostEqual(stats.variance([2, 4, 4, 4, 6, 6, 8, 8]), 4.5, places=3)
        self.assertAlmostEqual(stats.std([2, 2]), 0.0)

    def test_quantile(self):
        self.assertEqual(stats.quantile([1, 2, 3, 4, 5], 0.5), 3)
        self.assertIsNone(stats.quantile([], 0.5))
        self.assertIsNone(stats.quantile([1, 2], 1.5))

    def test_describe_ignores_non_numeric(self):
        d = stats.describe(["1", "bad", "3"])
        self.assertEqual(d["count"], 2)
        self.assertEqual(d["mean"], 2.0)

    def test_pearson(self):
        self.assertEqual(stats.pearson([1, 2, 3], [2, 4, 6]), 1.0)
        self.assertEqual(stats.pearson([1, 2, 3], [6, 4, 2]), -1.0)
        self.assertIsNone(stats.pearson([1], [2]))

    def test_linear_regression(self):
        r = stats.linear_regression([1, 2, 3, 4], [2, 4, 6, 8])
        self.assertAlmostEqual(r["slope"], 2.0)
        self.assertAlmostEqual(r["intercept"], 0.0)
        self.assertEqual(r["r_squared"], 1.0)

    def test_regression_no_variance(self):
        self.assertIsNone(stats.linear_regression([2, 2, 2], [1, 2, 3]))

    def test_histogram(self):
        h = stats.histogram([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], bins=5)
        self.assertEqual(len(h), 5)
        self.assertEqual(sum(b["count"] for b in h), 10)

    def test_histogram_constant(self):
        self.assertEqual(stats.histogram([3, 3, 3]), [{"lo": 3, "hi": 3, "count": 3}])

class ApiTests(TestCase):
    def setUp(self):
        self.c = Client()

    def _create(self):
        r = self.c.post("/api/datasets", data=json.dumps({"name": "t", "csv": CSV}), content_type="application/json")
        self.assertEqual(r.status_code, 201)
        return r.json()["id"]

    def test_health(self):
        self.assertEqual(self.c.get("/api/health").json()["status"], "ok")

    def test_create_and_list(self):
        pk = self._create()
        data = self.c.get("/api/datasets").json()["datasets"]
        self.assertTrue(any(d["id"] == pk for d in data))

    def test_create_sample(self):
        r = self.c.post("/api/datasets", data=json.dumps({"sample": True}), content_type="application/json")
        self.assertEqual(r.status_code, 201)
        self.assertIn("hours_studied", r.json()["columns"])

    def test_create_bad_csv_rejected(self):
        r = self.c.post("/api/datasets", data=json.dumps({"csv": "onlyheader\n"}), content_type="application/json")
        self.assertEqual(r.status_code, 400)

    def test_describe_all_and_column(self):
        pk = self._create()
        allstats = self.c.get(f"/api/datasets/{pk}/describe").json()["columns"]
        self.assertEqual(allstats["a"]["max"], 5.0)
        one = self.c.get(f"/api/datasets/{pk}/describe?column=b").json()["stats"]
        self.assertEqual(one["mean"], 6.0)
        self.assertEqual(self.c.get(f"/api/datasets/{pk}/describe?column=zz").status_code, 400)

    def test_correlation_endpoint(self):
        pk = self._create()
        r = self.c.get(f"/api/datasets/{pk}/correlation?x=a&y=b").json()
        self.assertEqual(r["pearson_r"], 1.0)
        self.assertEqual(self.c.get(f"/api/datasets/{pk}/correlation?x=a").status_code, 400)

    def test_regression_endpoint(self):
        pk = self._create()
        r = self.c.get(f"/api/datasets/{pk}/regression?x=a&y=b").json()
        self.assertAlmostEqual(r["slope"], 2.0)
        self.assertEqual(r["r_squared"], 1.0)

    def test_histogram_endpoint(self):
        pk = self._create()
        r = self.c.get(f"/api/datasets/{pk}/histogram?column=a&bins=2").json()
        self.assertEqual(len(r["bins"]), 2)
        self.assertEqual(self.c.get(f"/api/datasets/{pk}/histogram?column=a&bins=xx").status_code, 400)

    def test_detail_and_404(self):
        pk = self._create()
        self.assertEqual(self.c.get(f"/api/datasets/{pk}").json()["n_rows"], 5)
        self.assertEqual(self.c.get("/api/datasets/9999").status_code, 404)

    def test_dashboard_renders(self):
        self.assertEqual(self.c.get("/").status_code, 200)
