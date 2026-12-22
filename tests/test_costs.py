import unittest

import olca_schema as o
from config import client


class CostResultTest(unittest.TestCase):
    def setUp(self):
        euro = o.Currency(id="euro", name="Euro", code="EUR")
        euro.ref_currency = euro.to_ref()
        units = o.new_unit_group("Units of mass", "kg")
        mass = o.new_flow_property("Mass", units)
        r = o.new_elementary_flow("r", mass)
        p = o.new_product("p", mass)
        q = o.new_product("q", mass)

        # 1 EUR per kg p
        P = o.new_process("P")
        o.new_output(P, p, amount=1).is_quantitative_reference = True
        r_p = o.new_input(P, r, amount=1)
        r_p.cost_value = 1
        r_p.currency = euro.to_ref()

        # 4 EUR + 2 kg p per kg q
        Q = o.new_process("Q")
        o.new_output(Q, q, amount=1).is_quantitative_reference = True
        o.new_input(Q, p, amount=2).default_provider = P.to_ref()
        r_q = o.new_input(Q, r, amount=1)
        r_q.cost_value = 4
        r_q.currency = euro.to_ref()

        self.entities = [euro, units, mass, r, p, q, P, Q]
        client.put_all(*self.entities)
        self.p = o.TechFlow(provider=P.to_ref(), flow=p.to_ref())
        self.q = o.TechFlow(provider=Q.to_ref(), flow=q.to_ref())
        self.result = client.calculate(
            o.CalculationSetup(target=Q.to_ref(), amount=2, with_costs=True)
        )
        self.result.wait_until_ready()

    def tearDown(self):
        self.result.dispose()
        for entity in reversed(self.entities):
            client.delete(entity)

    def test_cost_values(self):
        r = self.result
        cases = [
            ("total costs", r.get_total_costs(), 12),
            ("direct costs of P", r.get_direct_costs_of(self.p), 4),
            ("direct costs of Q", r.get_direct_costs_of(self.q), 8),
            ("cost intensity of P", r.get_cost_intensities_of(self.p), 1),
            ("cost intensity of Q", r.get_cost_intensities_of(self.q), 6),
            ("total costs of P", r.get_total_costs_of(self.p), 4),
            ("total costs of Q", r.get_total_costs_of(self.q), 12),
        ]
        for name, value, expected in cases:
            with self.subTest(name):
                self.assertAlmostEqual(expected, value.amount)
                self.assertEqual("euro", value.currency.id)


if __name__ == "__main__":
    unittest.main()
