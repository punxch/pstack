import unittest

from reviewer import resolve


class ReviewerTest(unittest.TestCase):
    def test_old_settings_follow_workers_even_with_other_models_available(self):
        settings = """# defaults: 3
# budget: large (xhigh)
# swarm workers: high
# trail reviewer: low
swarm workers: worker
arena cross-judge pool: judge, older
"""
        self.assertEqual(resolve(settings, ["older", "judge", "worker"]),
                         dict(fork_turns="none", model="worker", reasoning_effort="high"))

    def test_pin_survives_worker_change(self):
        for worker in ("original", "new"):
            settings = f"""swarm workers: {worker}
# swarm workers: high
trail reviewer: original
# trail reviewer: medium
"""
            self.assertEqual(resolve(settings, ["original", "new"]),
                             dict(fork_turns="none", model="original", reasoning_effort="medium"))

    def test_unavailable_pin_never_falls_through(self):
        settings = "swarm workers: worker\ntrail reviewer: unavailable"
        with self.assertRaisesRegex(ValueError, "unavailable"):
            resolve(settings, ["worker", "older"])

    def test_alias_keeps_context_fresh_and_omits_model_and_effort(self):
        for role in ("trail reviewer", "swarm workers"):
            for alias in ("auto", "inherit-parent"):
                self.assertEqual(resolve(f"{role}: {alias}", []), {"fork_turns": "none"})

    def test_budget_when_no_effort_is_recorded(self):
        for budget, effort in (("large", "high"), ("medium", "medium"), ("small", "low")):
            settings = f"# budget: {budget}\ntrail reviewer: chosen"
            self.assertEqual(resolve(settings, ["chosen"])["reasoning_effort"], effort)

    def test_missing_roles_use_only_the_worker_default(self):
        default = "claude-opus-5-5-high-fast"
        self.assertEqual(resolve("", ["other", default])["model"], default)
        with self.assertRaisesRegex(ValueError, "unavailable"):
            resolve("", ["other"])

    def test_bad_effort_on_selected_role_is_reported(self):
        with self.assertRaisesRegex(ValueError, "effort"):
            resolve("# trail reviewer: max\ntrail reviewer: chosen", ["chosen"])

    def test_invalid_pin_is_not_a_missing_pin(self):
        for value in ("", "a, b", "a\ntrail reviewer: b"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                resolve("swarm workers: a\ntrail reviewer: " + value, ["a", "b"])


if __name__ == "__main__":
    unittest.main()
