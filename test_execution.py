import unittest

from validate_fills import compare

from execution import Quote, block_interval, fill_order, replay, summarize


class ExecutionTests(unittest.TestCase):
    def test_weighted_price_and_completion_across_levels(self):
        quotes = [Quote(0, 9900, ((10000, 2), (11000, 3)))]
        filled, cost, completed = fill_order(quotes, [0], [(0, 5)], 5, 10000)
        self.assertEqual((filled, completed), (5, 0))
        self.assertAlmostEqual(cost, 600)

    def test_slices_cannot_reuse_displayed_shares(self):
        quotes = [Quote(0, 9900, ((10000, 2),))]
        filled, _, completed = fill_order(quotes, [0], [(0, 2), (10, 2)], 4, 10000)
        self.assertEqual((filled, completed), (2, None))

    def test_trigger_uses_visible_quote_but_fill_uses_delayed_price(self):
        quotes = [
            Quote(0, 9900, ((10500, 1),)),
            Quote(100, 10000, ((10100, 1),)),
            Quote(130, 10000, ((10200, 1),)),
            Quote(1000, 10000, ((10300, 1),)),
        ]
        rows = {row["policy"]: row for row in replay(quotes, [1], 1000, 50, 1)}
        self.assertEqual(rows["wait_for_spread"]["completion_ms"], 150)
        self.assertEqual(rows["buy_now"]["completion_ms"], 50)
        self.assertAlmostEqual(rows["wait_for_spread"]["cost_bps"], 0)

    def test_partial_fills_stay_out_of_completed_cost_statistics(self):
        quotes = [Quote(0, 9900, ((10000, 2),)), Quote(1000, 9900, ((10000, 2),))]
        stats = list(summarize(list(replay(quotes, [4], 1000, 50, 5))))
        self.assertTrue(all(row["fill_pct"] == 50 for row in stats))
        self.assertTrue(all(row["complete"] == 0 and row["mean_bps_full"] is None
                            for row in stats))

    def test_depth_haircut_and_fee(self):
        quotes = [Quote(0, 9900, ((10000, 5),))]
        filled, cost, completed = fill_order(quotes, [0], [(0, 4)], 4, 10000, 50, .003)
        self.assertEqual((filled, completed), (2, None))
        self.assertAlmostEqual(cost, 30)

    def test_interval_uses_ratios_of_sums_and_requires_enough_blocks(self):
        self.assertIsNone(block_interval([(2, 1)] * 9))
        interval = block_interval([(2, 1), (20, 10)] * 5)
        self.assertEqual(interval, [2, 2])

    def test_depth_first_retries_after_insufficient_depth(self):
        quotes = [
            Quote(0, 9900, ((10000, 2),)),
            Quote(500, 9900, ((10100, 3),)),
            Quote(1000, 9900, ((10100, 3),)),
        ]
        rows = {row["policy"]: row for row in replay(quotes, [4], 1000, 0, 5)}
        self.assertEqual(rows["buy_now"]["filled"], 2)
        self.assertEqual(rows["depth_first"]["filled"], 4)
        self.assertEqual(rows["depth_first"]["completion_ms"], 500)

    def test_fill_error_scores_matched_orders_only(self):
        first = ("sample", 0, 5, "split")
        second = ("sample", 10, 5, "split")
        simulated = {first: (5, 3), second: (4, 2)}
        recorded = {first: (5, 2), second: (5, 3), ("other", 0, 5, "split"): (2, None)}
        result = compare(simulated, recorded)
        self.assertEqual(result["unmatched_recorded"], 1)
        self.assertEqual(result["completion_agreement_pct"], 50)
        self.assertEqual(result["mean_absolute_fill_error_shares"], .5)
        self.assertEqual(result["cost_bias_bps"], 1)

    def test_deadline_fallback_and_invalid_window(self):
        quotes = [Quote(0, 9900, ((11000, 5),)), Quote(1000, 9900, ((11100, 5),))]
        rows = {row["policy"]: row for row in replay(quotes, [1], 1000, 50, 5)}
        self.assertEqual(rows["wait_for_spread"]["completion_ms"], 1000)
        quotes.insert(1, Quote(500, 0, (), False))
        self.assertEqual(list(replay(quotes, [1], 1000, 50, 5)), [])


if __name__ == "__main__":
    unittest.main()
