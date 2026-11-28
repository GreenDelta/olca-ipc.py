import unittest
from unittest import mock

import olca_schema as o

from olca_ipc.rest import RestClient, RestResult

_URL = "http://localhost:8080/"

_IMPACT = {
    "@type": "ImpactValue",
    "impactCategory": {"@type": "ImpactCategory", "@id": "gwp"},
    "amount": 42.0,
}


class RestResultRouteTest(unittest.TestCase):
    """Checks the result routes of the REST client; needs no server."""

    def setUp(self):
        client = RestClient(_URL)
        self.result = RestResult(client, o.ResultState(id="r1"))

    def test_normalized_and_weighted_impacts(self):
        cases = [
            (self.result.get_normalized_impacts, "total-impacts/normalized"),
            (self.result.get_weighted_impacts, "total-impacts/weighted"),
        ]
        for method, route in cases:
            with self.subTest(route=route):
                with mock.patch("requests.get") as req:
                    req.return_value.status_code = 200
                    req.return_value.json.return_value = [_IMPACT]
                    values = method()
                self.assertEqual(
                    f"{_URL}result/r1/{route}", req.call_args.args[0]
                )
                self.assertEqual([42.0], [v.amount for v in values])


if __name__ == "__main__":
    unittest.main()
