"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

import math
from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    out = {"both_pass": 0, "both_fail": 0, "fixed": 0, "broken": 0}
    for cid in before.keys() & after.keys():
        b, a = bool(before[cid]), bool(after[cid])
        if b and a:
            out["both_pass"] += 1
        elif not b and not a:
            out["both_fail"] += 1
        elif not b and a:
            out["fixed"] += 1
        else:
            out["broken"] += 1
    return out


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    n = fixed + broken
    if n == 0:
        return 1.0
    k = min(fixed, broken)
    tail = sum(comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    sb = (sha_before or "").strip()
    sa = (sha_after or "").strip()
    sf = (frozen_sha or "").strip()
    return bool(sf) and sb == sa == sf


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    b_cases = before["case_pass_hat_k"]
    a_cases = after["case_pass_hat_k"]
    paired = paired_table(b_cases, a_cases)
    p = round(mcnemar_exact_p(paired["fixed"], paired["broken"]), 6)
    delta_pass = round(after["pass_hat_k"] - before["pass_hat_k"], 4)
    bc, ac = before["cost_per_solved_vnd"], after["cost_per_solved_vnd"]
    if math.isfinite(bc) and math.isfinite(ac):
        delta_cost = round(ac - bc, 4)
    else:
        delta_cost = ac - bc
    regressed = sorted(
        cid for cid in (b_cases.keys() & a_cases.keys())
        if b_cases[cid] and not a_cases[cid]
    )
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": paired,
        "mcnemar_p": p,
        "delta_pass_hat_k": delta_pass,
        "delta_cost_per_solved_vnd": delta_cost,
        "regressed_cases": regressed,
    }
