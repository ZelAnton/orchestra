"""Fixed pair identities; independent of runtime and report modules."""

PAIRS = {"pair_a": ("pair_opus", "pair_sol"),
         "pair_b": ("pair_astra", "pair_opus_max"),
         "final": ("pair_final_opus", "pair_final_fable")}
REPAIR_SCANNERS = ("repair_self", "repair_opus", "repair_astra")
PAIR_SCANNERS = (*tuple(role for roles in PAIRS.values() for role in roles), *REPAIR_SCANNERS)
PAIR_DISCUSSERS = tuple(role + "_discuss" for role in PAIR_SCANNERS)
PAIR_READONLY = (*PAIR_SCANNERS, *PAIR_DISCUSSERS, "pair_arbiter", "pair_complexity", "repair_evidence")
PAIR_WRITERS = ("pair_fix", "pair_cleanup", "pair_fix_high", "pair_cleanup_high", "repair_execute")
# Pair A executors. Each new outer pair starts their sessions again. repair_execute gets a new session for each batch.
PAIR_A_WRITERS = PAIR_WRITERS[:4]
PAIR_ROLES = (*PAIR_READONLY, *PAIR_WRITERS)
# After this many Pair A rounds, Pair B takes the open rows instead of another Pair A round.
# Normal stages need 3-5 rounds. Pair B checks the closure of the carried fixes and reviews on its own.
PAIR_A_ROUND_LIMIT = 5
# Outer rounds of each pair phase. A round past its limit stops before its discussion, and the next phase gets its rows.
# After the final limit, the open rows go to the stage tail, and the runtime stops before publication.
PAIR_ROUND_LIMITS = {"pair_a": PAIR_A_ROUND_LIMIT, "pair_b": 2, "final": 2}
# Static passes of one B/final repair gate. After the last pass, the gate tests its candidate without more fixes.
REPAIR_REVIEW_LIMIT = 3


def significant(decision):
    """Severity and required verification are independent of repair complexity."""
    return decision["blocking"] or decision["severity"] in ("critical", "high", "medium")


def pair_nodes(state):
    """Outer and active inner readers share retry/control ownership."""
    pair = state.get("pair_review")
    if pair:
        yield pair
        reader = (pair.get("repair") or {}).get("reader")
        if reader:
            yield reader
        auditor = (pair.get("repair") or {}).get("evidence_reader")
        if auditor:
            yield auditor
