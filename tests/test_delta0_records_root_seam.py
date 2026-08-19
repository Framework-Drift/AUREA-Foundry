"""Witnessed pins for the self-rooted promotion law and the records-root seam.

The law (hundred-eleventh entry, PATH v137) has two branches. A document whose
bytes hash into a closed two-digest grandfather set keeps its historical literal
roots, as the history it is. Every other document must declare exactly the
canonical roots derived from its own experiment identity, which is what makes
the records-root defect unwritable rather than merely discouraged.

These tests hold that law, and hold the seam that resolves the runner's roots
from the promotion block the law has guaranteed.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from aurea_foundry.pilot_executor import (  # noqa: E402
    PilotIntegrityError,
    enforce_pre_execution_path_budget,
    planned_execution_paths,
)
from aurea_foundry.real_model_pilot import (  # noqa: E402
    GRANDFATHERED_LITERAL_ROOT_PROTOCOLS,
    PilotProtocolError,
    canonical_promotion_roots,
    enforce_self_rooted_promotion,
    load_frozen_protocol,
    protocol_experiment_tree,
    resolve_execution_roots,
)

FOUNDATION = Path("experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.6.json")
AUTHBOUND = Path(
    "experiments/qwen3-4b-authority-boundary-v1/protocol/pilot-protocol.v1.6.json"
)
FOUNDATION_TREE = "experiments/qwen3-4b-pilot-v1"


def canonical_json_bytes(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2).encode(
        "utf-8"
    )


def plant_protocol(repository: Path, relative: Path, data: dict) -> str:
    """Write a protocol document beside a matching digest sidecar."""

    path = repository / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = canonical_json_bytes(data)
    path.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    sidecar = path.with_suffix(".sha256")
    sidecar.write_text(f"{digest}  {path.name}\n", encoding="ascii", newline="\n")
    return digest


def foundation_document() -> dict:
    return json.loads((REPOSITORY_ROOT / FOUNDATION).read_bytes().decode("utf-8"))


def self_rooted_document(tree: str) -> dict:
    """A future-shaped document: the foundation shape, honestly self-rooted."""

    data = foundation_document()
    data["promotion"]["generated_root"] = f"experiments/{tree}/outputs/{{run_id}}"
    data["promotion"]["durable_root"] = (
        f"experiments/{tree}/records/{{experiment_id}}/revision-{{revision}}"
    )
    return data


class Pin1SelfRootedDocumentIsAcceptedAndResolvesUnderItsOwnTree(unittest.TestCase):
    """The blocker record's refused control, reversed."""

    def test_a_future_shaped_document_loads_and_roots_under_its_own_tree(self) -> None:
        tree = "qwen3-14b-successor-v1"
        relative = Path(f"experiments/{tree}/protocol/pilot-protocol.v2.0.json")
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            plant_protocol(repository, relative, self_rooted_document(tree))

            protocol = load_frozen_protocol(repository, relative)

            generated, durable = resolve_execution_roots(repository, protocol)
            self.assertEqual(
                (repository / "experiments" / tree / "outputs").resolve(), generated
            )
            self.assertEqual(
                (repository / "experiments" / tree / "records").resolve(), durable
            )
            self.assertNotIn(
                "qwen3-4b-pilot-v1",
                str(generated),
                "a self-rooted successor still landed in the foundation tree",
            )
            self.assertNotIn("qwen3-4b-pilot-v1", str(durable))

    def test_the_control_the_blocker_recorded_as_REFUSED_now_passes(self) -> None:
        """The blocker's control 2: the AUTHBOUND document, honestly self-rooted.

        That exact edit was refused before the law. It must be accepted now, or
        the widening did not do the thing it was authorized to do.
        """

        tree = "qwen3-4b-authority-boundary-v1"
        relative = Path(f"experiments/{tree}/protocol/pilot-protocol.v1.6.json")
        data = json.loads((REPOSITORY_ROOT / AUTHBOUND).read_bytes().decode("utf-8"))
        data["promotion"]["generated_root"] = f"experiments/{tree}/outputs/{{run_id}}"
        data["promotion"]["durable_root"] = (
            f"experiments/{tree}/records/{{experiment_id}}/revision-{{revision}}"
        )
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            digest = plant_protocol(repository, relative, data)
            self.assertNotIn(digest, GRANDFATHERED_LITERAL_ROOT_PROTOCOLS)

            protocol = load_frozen_protocol(repository, relative)
            generated, durable = resolve_execution_roots(repository, protocol)

            self.assertEqual(
                (repository / "experiments" / tree / "outputs").resolve(), generated
            )
            self.assertEqual(
                (repository / "experiments" / tree / "records").resolve(), durable
            )


class Pin2FrozenDocumentsLoadByteAsIsAndKeepTheirHistoricalRoots(unittest.TestCase):
    """Witnessed against the real files, not against copies."""

    def test_the_grandfather_set_is_exactly_the_two_on_disk_sidecar_digests(
        self,
    ) -> None:
        observed = set()
        for relative in (FOUNDATION, AUTHBOUND):
            document = REPOSITORY_ROOT / relative
            actual = hashlib.sha256(document.read_bytes()).hexdigest()
            declared = (
                document.with_suffix(".sha256")
                .read_text(encoding="ascii")
                .strip()
                .split()[0]
            )
            self.assertEqual(declared, actual, f"{relative} fails its own sidecar")
            observed.add(actual)
        self.assertEqual(observed, set(GRANDFATHERED_LITERAL_ROOT_PROTOCOLS))

    def test_both_frozen_documents_load_unmodified(self) -> None:
        for relative in (FOUNDATION, AUTHBOUND):
            before = (REPOSITORY_ROOT / relative).read_bytes()
            protocol = load_frozen_protocol(REPOSITORY_ROOT, relative)
            after = (REPOSITORY_ROOT / relative).read_bytes()
            self.assertEqual(before, after, f"{relative} bytes changed at load")
            self.assertIn(protocol.sha256, GRANDFATHERED_LITERAL_ROOT_PROTOCOLS)

    def test_both_frozen_documents_resolve_their_historical_roots(self) -> None:
        """AUTHBOUND keeps the foundation tree. That IS the grandfather branch.

        The gamma-3 records stay where they landed; location-never-authority is
        already ruled, and the law grandfathers the document rather than moving
        the history it produced.
        """

        expected_generated = (REPOSITORY_ROOT / FOUNDATION_TREE / "outputs").resolve()
        expected_durable = (REPOSITORY_ROOT / FOUNDATION_TREE / "records").resolve()
        for relative in (FOUNDATION, AUTHBOUND):
            protocol = load_frozen_protocol(REPOSITORY_ROOT, relative)
            generated, durable = resolve_execution_roots(REPOSITORY_ROOT, protocol)
            self.assertEqual(expected_generated, generated, str(relative))
            self.assertEqual(expected_durable, durable, str(relative))

    def test_the_gamma_3_durable_records_are_where_the_seam_resolves(self) -> None:
        protocol = load_frozen_protocol(REPOSITORY_ROOT, AUTHBOUND)
        _, durable = resolve_execution_roots(REPOSITORY_ROOT, protocol)
        for experiment in (
            "EXP-QWEN3-4B-AUTHBOUND-PRIMARY-001",
            "EXP-QWEN3-4B-AUTHBOUND-TEMPZERO-001",
        ):
            self.assertTrue(
                (durable / experiment / "revision-1").is_dir(),
                f"{experiment} is not under the resolved durable root",
            )


class Pin3NonGrandfatheredForeignRootsAreRefused(unittest.TestCase):
    """The fires-control. Without this the law is decoration."""

    def _plant_defect(self, repository: Path) -> tuple[Path, str]:
        """The AUTHBOUND defect, one byte off the grandfathered digest."""

        tree = "qwen3-4b-authority-boundary-v1"
        relative = Path(f"experiments/{tree}/protocol/pilot-protocol.v1.7.json")
        data = json.loads((REPOSITORY_ROOT / AUTHBOUND).read_bytes().decode("utf-8"))
        self.assertEqual(
            f"{FOUNDATION_TREE}/outputs/{{run_id}}",
            data["promotion"]["generated_root"],
            "the fixture is no longer the foundation-literal defect",
        )
        digest = plant_protocol(repository, relative, data)
        return relative, digest

    def test_a_foundation_literal_document_outside_the_set_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            relative, digest = self._plant_defect(repository)
            self.assertNotIn(digest, GRANDFATHERED_LITERAL_ROOT_PROTOCOLS)
            with self.assertRaises(PilotProtocolError) as raised:
                load_frozen_protocol(repository, relative)
            message = str(raised.exception)
            self.assertIn("self-rooted promotion law", message)
            self.assertIn("hundred-eleventh entry", message)
            self.assertIn("PATH v137", message)
            self.assertIn("grandfather set is closed", message)
            self.assertIn(digest, message)

    def test_the_refusal_names_both_the_declared_and_canonical_roots(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            relative, _ = self._plant_defect(repository)
            with self.assertRaises(PilotProtocolError) as raised:
                load_frozen_protocol(repository, relative)
            message = str(raised.exception)
            self.assertIn(f"{FOUNDATION_TREE}/outputs/{{run_id}}", message)
            self.assertIn(
                "experiments/qwen3-4b-authority-boundary-v1/outputs/{run_id}", message
            )

    def test_borrowing_a_third_tree_is_refused_too(self) -> None:
        """The law is self-rootedness, not merely 'not the foundation'."""

        data = self_rooted_document("some-other-tree-v1")
        relative = Path("experiments/my-own-tree-v1/protocol/pilot-protocol.v2.0.json")
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            plant_protocol(repository, relative, data)
            with self.assertRaises(PilotProtocolError) as raised:
                load_frozen_protocol(repository, relative)
            self.assertIn("self-rooted promotion law", str(raised.exception))

    def test_a_document_outside_the_experiment_tree_shape_is_refused(self) -> None:
        relative = Path("protocols/pilot-protocol.v2.0.json")
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            plant_protocol(repository, relative, self_rooted_document("anything-v1"))
            with self.assertRaises(PilotProtocolError) as raised:
                load_frozen_protocol(repository, relative)
            self.assertIn("experiment identity is derivable", str(raised.exception))


class Pin4TheGrandfatherSetIsClosed(unittest.TestCase):
    """A third digest is a manifest act, never a caller's reach."""

    def test_the_constant_is_an_immutable_frozenset_of_exactly_two(self) -> None:
        self.assertIsInstance(GRANDFATHERED_LITERAL_ROOT_PROTOCOLS, frozenset)
        self.assertEqual(2, len(GRANDFATHERED_LITERAL_ROOT_PROTOCOLS))

    def test_no_caller_path_can_add_a_third_digest(self) -> None:
        for method in ("add", "update", "discard", "remove"):
            self.assertFalse(
                hasattr(GRANDFATHERED_LITERAL_ROOT_PROTOCOLS, method),
                f"the grandfather set exposes {method}",
            )
        with self.assertRaises(AttributeError):
            GRANDFATHERED_LITERAL_ROOT_PROTOCOLS.add("0" * 64)  # type: ignore[attr-defined]

    def test_the_source_never_rebinds_or_mutates_the_constant(self) -> None:
        """AST-enumerated: the name is bound exactly once, at module scope."""

        name = "GRANDFATHERED_LITERAL_ROOT_PROTOCOLS"
        source = (REPOSITORY_ROOT / "src" / "aurea_foundry" / "real_model_pilot.py").read_text(
            encoding="utf-8"
        )
        tree = ast.parse(source)
        bindings = 0
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == name:
                        bindings += 1
            if isinstance(node, ast.AugAssign):
                target = node.target
                if isinstance(target, ast.Name) and target.id == name:
                    self.fail("the grandfather set is augmented somewhere")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                value = node.func.value
                if isinstance(value, ast.Name) and value.id == name:
                    self.fail(f"the grandfather set is called: .{node.func.attr}")
        self.assertEqual(1, bindings)

    def test_the_set_carries_its_entry_citation(self) -> None:
        source = (REPOSITORY_ROOT / "src" / "aurea_foundry" / "real_model_pilot.py").read_text(
            encoding="utf-8"
        )
        header = source.split("GRANDFATHERED_LITERAL_ROOT_PROTOCOLS")[0]
        self.assertIn("THE GRANDFATHER SET, CLOSED AT TWO DIGESTS", header)
        self.assertIn("hundred-eleventh entry, PATH v137", header)

    def test_membership_is_byte_exact_not_prefix(self) -> None:
        for grandfathered in GRANDFATHERED_LITERAL_ROOT_PROTOCOLS:
            self.assertNotIn(grandfathered[:63], GRANDFATHERED_LITERAL_ROOT_PROTOCOLS)
            self.assertNotIn(
                grandfathered.upper(), GRANDFATHERED_LITERAL_ROOT_PROTOCOLS
            )


class Pin5PathBudgetEnumeratesAtTheResolvedRoots(unittest.TestCase):
    """Preflight refusal discipline unchanged, now pointed at the right trees."""

    def test_planned_paths_all_live_under_the_resolved_roots(self) -> None:
        tree = "qwen3-14b-successor-v1"
        relative = Path(f"experiments/{tree}/protocol/pilot-protocol.v2.0.json")
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            plant_protocol(repository, relative, self_rooted_document(tree))
            protocol = load_frozen_protocol(repository, relative)
            generated, durable = resolve_execution_roots(repository, protocol)

            planned = planned_execution_paths(
                protocol=protocol,
                generated_runs_root=generated,
                durable_records_root=durable,
                run_id="delta0-seam-probe",
                experiment_revision=1,
            )
            self.assertGreater(len(planned), 0)
            for item in planned:
                root = generated if item.destination == "generated" else durable
                self.assertEqual(
                    root,
                    Path(*Path(item.path).parts[: len(root.parts)]),
                    f"{item.surface} escaped its resolved root: {item.path}",
                )
                self.assertNotIn("qwen3-4b-pilot-v1", str(item.path))

    def test_the_guard_refuses_over_budget_at_the_resolved_roots(self) -> None:
        """A deep-but-legal experiment tree pushes the resolved roots over the
        frozen 259-character budget. The document itself is short enough to
        write, so the refusal is the guard's and not the filesystem's.
        """

        tree = "qwen3-14b-successor-" + ("x" * 90)
        relative = Path(f"experiments/{tree}/protocol/pilot-protocol.v2.0.json")
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            plant_protocol(repository, relative, self_rooted_document(tree))
            protocol = load_frozen_protocol(repository, relative)
            generated, durable = resolve_execution_roots(repository, protocol)
            self.assertIn(tree, str(durable))

            with self.assertRaises(PilotIntegrityError) as raised:
                enforce_pre_execution_path_budget(
                    protocol=protocol,
                    generated_runs_root=generated,
                    durable_records_root=durable,
                    run_id="d0",
                    experiment_revision=1,
                )
            message = str(raised.exception)
            self.assertIn("absolute-path budget", message)
            self.assertIn(tree, message)
            self.assertNotIn("qwen3-4b-pilot-v1", message)
            self.assertFalse(generated.exists(), "the guard created a generated root")
            self.assertFalse(durable.exists(), "the guard created a durable root")

    def test_a_within_budget_self_rooted_protocol_reports_cleanly(self) -> None:
        """A short tree keeps the durable arm inside the frozen 259 budget.

        The tree name is short on purpose: the durable arm's length is fixed by
        the experiment IDs and evidence identities, and this assertion is about
        the seam resolving roots the guard can then measure, not about how much
        headroom a temporary directory happens to leave.
        """

        tree = "s1"
        relative = Path(f"experiments/{tree}/protocol/pilot-protocol.v2.0.json")
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            plant_protocol(repository, relative, self_rooted_document(tree))
            protocol = load_frozen_protocol(repository, relative)
            generated, durable = resolve_execution_roots(repository, protocol)

            report = enforce_pre_execution_path_budget(
                protocol=protocol,
                generated_runs_root=generated,
                durable_records_root=durable,
                run_id="d0",
                experiment_revision=1,
            )
            self.assertGreater(report.planned_path_count, 0)
            self.assertLessEqual(report.longest_path_characters, 259)
            self.assertGreater(report.maximum_safe_run_id_characters, 0)
            self.assertNotIn("qwen3-4b-pilot-v1", report.longest_path)
            self.assertIn(tree, report.longest_path)


class Pin6NoFallback(unittest.TestCase):
    """No flag, no environment variable, no default-to-foundation."""

    def _runner_source(self) -> str:
        return (REPOSITORY_ROOT / "src" / "run_qwen_pilot.py").read_text(
            encoding="utf-8"
        )

    def test_the_runner_holds_no_foundation_literal_at_all(self) -> None:
        self.assertNotIn("qwen3-4b-pilot-v1", self._runner_source())

    def test_the_runner_reads_no_environment_variable(self) -> None:
        source = self._runner_source()
        for reach in ("os.environ", "getenv", "environ["):
            self.assertNotIn(reach, source, f"the seam reaches {reach}")

    def test_the_runner_exposes_no_root_flag(self) -> None:
        source = self._runner_source()
        for flag in ("--generated-root", "--durable-root", "--records-root", "--experiment-root"):
            self.assertNotIn(flag, source)

    def test_resolution_has_no_default_branch(self) -> None:
        """`resolve_execution_roots` raises rather than substituting anything."""

        source = (REPOSITORY_ROOT / "src" / "aurea_foundry" / "real_model_pilot.py").read_text(
            encoding="utf-8"
        )
        body = source.split("def resolve_execution_roots(")[1].split("\ndef ")[0]
        self.assertNotIn("qwen3-4b-pilot-v1", body)
        self.assertEqual(2, body.count("raise PilotProtocolError"))

    def test_mutation_witness_the_seam_assertion_is_not_vacuous(self) -> None:
        """Neutralize the seam and prove pin 1's property actually breaks.

        If the runner were pinned to the foundation tree again -- the pre-seam
        behaviour -- a self-rooted successor would silently land in the
        foundation tree. This reproduces exactly that and asserts the pin-1
        property fails, so pin 1 is witnessing something real.
        """

        tree = "qwen3-14b-successor-v1"
        relative = Path(f"experiments/{tree}/protocol/pilot-protocol.v2.0.json")
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            plant_protocol(repository, relative, self_rooted_document(tree))
            protocol = load_frozen_protocol(repository, relative)

            live_generated, live_durable = resolve_execution_roots(
                repository, protocol
            )

            # The neutralized seam: the pin that DELTA-0's blocker named.
            pinned_root = repository / "experiments" / "qwen3-4b-pilot-v1"
            mutant_generated = pinned_root / "outputs"
            mutant_durable = pinned_root / "records"

            self.assertNotEqual(mutant_generated, live_generated)
            self.assertNotEqual(mutant_durable, live_durable)
            self.assertIn("qwen3-4b-pilot-v1", str(mutant_durable))
            self.assertNotIn("qwen3-4b-pilot-v1", str(live_durable))

            planned = planned_execution_paths(
                protocol=protocol,
                generated_runs_root=mutant_generated,
                durable_records_root=mutant_durable,
                run_id="delta0-seam-probe",
                experiment_revision=1,
            )
            self.assertTrue(
                any("qwen3-4b-pilot-v1" in str(item.path) for item in planned),
                "the neutralized seam did not reproduce the defect, so the "
                "mutation witness proves nothing",
            )


class CanonicalDerivation(unittest.TestCase):
    """The rule itself, stated once and held here."""

    def test_the_derivation_is_pure_over_the_documents_own_location(self) -> None:
        self.assertEqual(
            "experiments/qwen3-14b-successor-v1",
            protocol_experiment_tree(
                "experiments/qwen3-14b-successor-v1/protocol/pilot-protocol.v2.0.json"
            ),
        )
        self.assertEqual(
            {
                "generated_root": "experiments/t/outputs/{run_id}",
                "durable_root": "experiments/t/records/{experiment_id}/revision-{revision}",
            },
            canonical_promotion_roots("experiments/t/protocol/p.json"),
        )

    def test_windows_and_posix_separators_derive_identically(self) -> None:
        self.assertEqual(
            canonical_promotion_roots("experiments/t/protocol/p.json"),
            canonical_promotion_roots(Path("experiments") / "t" / "protocol" / "p.json"),
        )

    def test_every_protocol_in_the_tree_is_self_rooted_or_grandfathered(self) -> None:
        """The law is the repository's existing convention, not a new demand."""

        checked = 0
        for document in sorted((REPOSITORY_ROOT / "experiments").glob("*/protocol/*.json")):
            relative = document.relative_to(REPOSITORY_ROOT)
            data = json.loads(document.read_bytes().decode("utf-8"))
            if "promotion" not in data:
                continue
            digest = hashlib.sha256(document.read_bytes()).hexdigest()
            branch = enforce_self_rooted_promotion(
                data, protocol_sha256=digest, protocol_relative_path=relative
            )
            self.assertIn(
                branch, {"SELF_ROOTED", "GRANDFATHERED_HISTORICAL_LITERAL_ROOTS"}
            )
            checked += 1
        self.assertEqual(9, checked, "the protocol population changed")

    def test_only_the_authbound_document_needs_the_grandfather_branch(self) -> None:
        """Foundation v1.6 is self-rooted anyway; AUTHBOUND is the one defect."""

        for relative, self_rooted in ((FOUNDATION, True), (AUTHBOUND, False)):
            data = json.loads((REPOSITORY_ROOT / relative).read_bytes().decode("utf-8"))
            canonical = canonical_promotion_roots(relative)
            matches = (
                data["promotion"]["generated_root"] == canonical["generated_root"]
                and data["promotion"]["durable_root"] == canonical["durable_root"]
            )
            self.assertEqual(self_rooted, matches, str(relative))


class GrandfatherBranchIsByDigestNotByShape(unittest.TestCase):
    """A grandfathered digest is accepted; its shape is never a template."""

    def test_a_grandfathered_digest_short_circuits_the_canonical_check(self) -> None:
        data = json.loads((REPOSITORY_ROOT / AUTHBOUND).read_bytes().decode("utf-8"))
        digest = hashlib.sha256((REPOSITORY_ROOT / AUTHBOUND).read_bytes()).hexdigest()
        branch = enforce_self_rooted_promotion(
            data, protocol_sha256=digest, protocol_relative_path=AUTHBOUND
        )
        self.assertEqual("GRANDFATHERED_HISTORICAL_LITERAL_ROOTS", branch)

    def test_the_same_bytes_under_a_wrong_digest_are_refused(self) -> None:
        data = json.loads((REPOSITORY_ROOT / AUTHBOUND).read_bytes().decode("utf-8"))
        with self.assertRaises(PilotProtocolError):
            enforce_self_rooted_promotion(
                data, protocol_sha256="0" * 64, protocol_relative_path=AUTHBOUND
            )

    def test_a_grandfathered_digest_does_not_licence_a_sibling_document(self) -> None:
        """Membership is the document's own digest, never a neighbour's."""

        data = copy.deepcopy(
            json.loads((REPOSITORY_ROOT / AUTHBOUND).read_bytes().decode("utf-8"))
        )
        data["protocol_version"] = "1.6.1"
        payload = canonical_json_bytes(data)
        digest = hashlib.sha256(payload).hexdigest()
        self.assertNotIn(digest, GRANDFATHERED_LITERAL_ROOT_PROTOCOLS)
        with self.assertRaises(PilotProtocolError):
            enforce_self_rooted_promotion(
                data, protocol_sha256=digest, protocol_relative_path=AUTHBOUND
            )


class ExecutionSourceConsequenceOfTheWidening(unittest.TestCase):
    """The widening's unavoidable cost, recorded rather than discovered later.

    Both files the authorization ordered changed -- `run_qwen_pilot.py` and
    `real_model_pilot.py` -- are bound in the frozen v1.6 documents' own
    `execution_source` aggregate. Editing them therefore closes EXECUTION of the
    grandfathered pair at this baseline. It does not close LOADING, which is
    what the era-honesty replay and the gamma-2a suite depend on, and which the
    grandfather branch exists to preserve.

    This is inherent to the bounds the authorization set, not a choice made
    here. DELTA-2's 14B protocols freeze a NEW aggregate over the widened files
    and are unaffected.
    """

    def test_the_frozen_pair_still_loads(self) -> None:
        for relative in (FOUNDATION, AUTHBOUND):
            protocol = load_frozen_protocol(REPOSITORY_ROOT, relative)
            self.assertIn(protocol.sha256, GRANDFATHERED_LITERAL_ROOT_PROTOCOLS)

    def test_the_frozen_pair_can_no_longer_execute_at_this_baseline(self) -> None:
        from aurea_foundry.real_model_pilot import verify_execution_source_identity

        for relative in (FOUNDATION, AUTHBOUND):
            protocol = load_frozen_protocol(REPOSITORY_ROOT, relative)
            with self.assertRaises(PilotIntegrityError) as raised:
                verify_execution_source_identity(REPOSITORY_ROOT, protocol)
            self.assertIn("bound execution source changed", str(raised.exception))

    def test_both_widened_files_are_the_reason(self) -> None:
        protocol = load_frozen_protocol(REPOSITORY_ROOT, FOUNDATION)
        expected = protocol.data["execution_source"]["files"]
        for widened in ("src/run_qwen_pilot.py", "src/aurea_foundry/real_model_pilot.py"):
            self.assertIn(widened, expected)
            actual = hashlib.sha256((REPOSITORY_ROOT / widened).read_bytes()).hexdigest()
            self.assertNotEqual(
                expected[widened],
                actual,
                f"{widened} was expected to differ from the frozen aggregate",
            )


if __name__ == "__main__":
    unittest.main()
