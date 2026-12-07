from django.test import TestCase


class JobsEndpointTests(TestCase):
    def test_healthcheck_returns_200(self):
        res = self.client.get("/healthcheck/")
        self.assertEqual(res.status_code, 200)

    def test_home_page_renders_job_list_html(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Fresher Job Feed")

    def test_jobs_endpoint_filters_and_sorts_newest_first(self):
        res = self.client.get("/jobs", {"city": "Pune", "q": "analyst"})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)
        dates = [j["posted_on"] for j in data]
        self.assertEqual(dates, sorted(dates, reverse=True))
        for job in data:
            self.assertEqual(job["city"], "Pune")
            self.assertIn("analyst", job["title"].lower())

    def test_jobs_endpoint_experience_filters(self):
        res_all = self.client.get("/jobs", {"experience": "all"})
        res_exp = self.client.get("/jobs", {"experience": "experienced"})
        res_range = self.client.get("/jobs", {"experience": "1-3 years"})
        self.assertEqual(res_all.status_code, 200)
        self.assertEqual(res_exp.status_code, 200)
        self.assertEqual(res_range.status_code, 200)
        self.assertGreater(len(res_all.json()), len(res_exp.json()))
        self.assertTrue(all(j["experience"] == "1-3 years" for j in res_range.json()))

    def test_jobs_endpoint_rejects_post(self):
        res = self.client.post("/jobs")
        self.assertEqual(res.status_code, 405)
