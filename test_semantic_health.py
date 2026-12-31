# SPDX-FileCopyrightText: 2026 Brandon Ray Davis
# SPDX-License-Identifier: MIT

import unittest

from semantic_health import HealthSample, HealthState, assess


class SemanticHealthTests(unittest.TestCase):
    def test_nonfinite_telemetry_inputs_are_rejected(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            for age, limit in ((value, 5.0), (1.0, value)):
                with self.subTest(age=age, limit=limit):
                    with self.assertRaises(ValueError):
                        assess(HealthSample(True, True, age, limit))

    def test_exact_age_limit_is_inclusive(self):
        self.assertTrue(assess(HealthSample(True, True, 5.0, 5.0)).service_ready)
        self.assertFalse(assess(HealthSample(True, True, 5.01, 5.0)).service_ready)

    def test_healthy_requires_process_endpoint_freshness_and_capacity(self):
        result = assess(
            HealthSample(
                process_alive=True,
                endpoint_accepting=True,
                telemetry_age_seconds=1.0,
                telemetry_max_age_seconds=5.0,
                operational_entities=6,
                expected_min_entities=1,
            )
        )
        self.assertEqual(result.state, HealthState.HEALTHY)
        self.assertTrue(result.service_ready)
        self.assertEqual(result.reasons, ())

    def test_dead_process_is_unavailable(self):
        result = assess(
            HealthSample(
                process_alive=False,
                endpoint_accepting=True,
                telemetry_age_seconds=1.0,
                telemetry_max_age_seconds=5.0,
            )
        )
        self.assertEqual(result.state, HealthState.UNAVAILABLE)
        self.assertFalse(result.service_ready)
        self.assertEqual(result.reasons, ("process_not_alive",))

    def test_live_router_that_cannot_accept_is_degraded(self):
        result = assess(
            HealthSample(
                process_alive=True,
                endpoint_accepting=False,
                telemetry_age_seconds=1.0,
                telemetry_max_age_seconds=5.0,
            )
        )
        self.assertEqual(result.state, HealthState.DEGRADED)
        self.assertIn("endpoint_not_accepting", result.reasons)

    def test_live_process_with_frozen_telemetry_is_stale(self):
        result = assess(
            HealthSample(
                process_alive=True,
                endpoint_accepting=True,
                telemetry_age_seconds=10.0,
                telemetry_max_age_seconds=5.0,
            )
        )
        self.assertEqual(result.state, HealthState.STALE)
        self.assertIn("telemetry_stale", result.reasons)

    def test_missing_telemetry_is_stale(self):
        result = assess(
            HealthSample(
                process_alive=True,
                endpoint_accepting=True,
                telemetry_age_seconds=None,
                telemetry_max_age_seconds=5.0,
            )
        )
        self.assertEqual(result.state, HealthState.STALE)
        self.assertIn("telemetry_missing", result.reasons)

    def test_live_fleet_with_no_operational_robot_is_degraded(self):
        result = assess(
            HealthSample(
                process_alive=True,
                endpoint_accepting=True,
                telemetry_age_seconds=1.0,
                telemetry_max_age_seconds=5.0,
                operational_entities=0,
                expected_min_entities=1,
            )
        )
        self.assertEqual(result.state, HealthState.DEGRADED)
        self.assertIn("operational_entity_count_below_minimum", result.reasons)

    def test_stale_takes_precedence_over_degraded_reasons(self):
        result = assess(
            HealthSample(
                process_alive=True,
                endpoint_accepting=False,
                telemetry_age_seconds=10.0,
                telemetry_max_age_seconds=5.0,
                operational_entities=0,
                expected_min_entities=1,
            )
        )
        self.assertEqual(result.state, HealthState.STALE)
        self.assertEqual(
            set(result.reasons),
            {
                "endpoint_not_accepting",
                "telemetry_stale",
                "operational_entity_count_below_minimum",
            },
        )

    def test_negative_threshold_is_rejected(self):
        with self.assertRaises(ValueError):
            assess(
                HealthSample(
                    process_alive=True,
                    endpoint_accepting=True,
                    telemetry_age_seconds=1.0,
                    telemetry_max_age_seconds=-1.0,
                )
            )

    def test_whole_fleet_counts_preserve_readiness(self):
        for count in (0, 1, 2.0, 10**400):
            with self.subTest(count=count):
                result = assess(HealthSample(True, True, 1.0, 5.0, count, count))
                self.assertTrue(result.service_ready)

    def test_operational_entity_count_must_be_a_non_negative_integer(self):
        for count in (-1, 1.5, True, False, "1", float("nan"), float("inf"), float("-inf")):
            with self.subTest(count=count):
                with self.assertRaises(ValueError):
                    assess(
                        HealthSample(
                            True,
                            True,
                            1.0,
                            5.0,
                            operational_entities=count,
                        )
                    )

    def test_expected_min_entity_count_must_be_a_non_negative_integer(self):
        for count in (-1, 1.5, True, False, "1", float("nan"), float("inf"), float("-inf")):
            with self.subTest(count=count):
                with self.assertRaises(ValueError):
                    assess(
                        HealthSample(
                            True,
                            True,
                            1.0,
                            5.0,
                            expected_min_entities=count,
                        )
                    )


    def test_missing_capacity_when_minimum_is_configured(self):
        for minimum in (0, 1):
            with self.subTest(minimum=minimum):
                sample = HealthSample(True, True, 1.0, 5.0, None, minimum)
                self.assertTrue(assess(sample).service_ready)
                result = assess(sample, require_capacity_observation=True)
                self.assertEqual(result.state, HealthState.DEGRADED)
                self.assertFalse(result.service_ready)
                self.assertIn("operational_entity_count_missing", result.reasons)

    def test_strict_capacity_preserves_known_counts_and_unconfigured_minimum(self):
        for count, minimum, ready in ((None, None, True), (0, 0, True),
                                       (0, 1, False), (1, 1, True)):
            with self.subTest(count=count, minimum=minimum):
                sample = HealthSample(True, True, 5.0, 5.0, count, minimum)
                self.assertEqual(assess(sample), assess(
                    sample, require_capacity_observation=True))
                self.assertEqual(assess(sample).service_ready, ready)

    def test_missing_capacity_preserves_unavailable_and_stale_precedence(self):
        result = assess(HealthSample(False, True, 1.0, 5.0, None, 1),
                        require_capacity_observation=True)
        self.assertEqual(result.state, HealthState.UNAVAILABLE)
        result = assess(HealthSample(True, False, 5.01, 5.0, None, 1),
                        require_capacity_observation=True)
        self.assertEqual(result.state, HealthState.STALE)
        self.assertEqual(set(result.reasons), {"endpoint_not_accepting",
                         "telemetry_stale", "operational_entity_count_missing"})

    def test_capacity_policy_requires_boolean(self):
        for value in (None, 0, 1, "true"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    assess(HealthSample(True, True, 5.0, 5.0),
                           require_capacity_observation=value)


if __name__ == "__main__":
    unittest.main()
