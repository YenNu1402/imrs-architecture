"""
Execution Governor dạng máy trạng thái (Mở rộng Lab 6 - Chỉ dùng thư viện chuẩn Python).
Kiểm soát: MAX_GOVERNOR_LOOPS, TOKEN_BUDGET và chuyển trạng thái FAILED có thông báo rõ ràng.
"""

from enum import Enum
from typing import List, Tuple


class GovernorState(str, Enum):
    INIT = "INIT"
    PLANNING = "PLANNING"
    EXECUTING_TOOL = "EXECUTING_TOOL"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ExecutionGovernor:
    def __init__(self, max_loops: int = 5, token_budget: int = 8192) -> None:
        self.max_loops = max_loops
        self.token_budget = token_budget
        self.state = GovernorState.INIT
        self.loop_count = 0
        self.tokens_used = 0
        self.audit_trail: List[str] = []

    def run_task(self, simulated_steps: List[Tuple[str, int, bool]]) -> GovernorState:
        """
        simulated_steps: danh sách (tên_bước, số_token_tiêu_tốn, thành_công_hay_không)
        """
        self.state = GovernorState.PLANNING
        for step_name, step_tokens, is_ok in simulated_steps:
            self.loop_count += 1
            if self.loop_count > self.max_loops:
                self.state = GovernorState.FAILED
                self.audit_trail.append(
                    f"[FAILED] Vượt quá giới hạn vòng lặp (MAX_GOVERNOR_LOOPS={self.max_loops})."
                )
                return self.state

            self.tokens_used += step_tokens
            if self.tokens_used > self.token_budget:
                self.state = GovernorState.FAILED
                self.audit_trail.append(
                    f"[FAILED] Vượt ngân sách token ({self.tokens_used} > {self.token_budget})."
                )
                return self.state

            self.state = GovernorState.EXECUTING_TOOL
            status = "OK" if is_ok else "TOOL_ERROR"
            self.audit_trail.append(
                f"Loop {self.loop_count}: {step_name} | tokens={step_tokens} (sum={self.tokens_used}) | {status}"
            )
            if not is_ok and step_name == "DONE":
                self.state = GovernorState.FAILED
                return self.state
            if is_ok and step_name == "DONE":
                self.state = GovernorState.COMPLETED
                return self.state

            self.state = GovernorState.PLANNING

        self.state = GovernorState.FAILED
        self.audit_trail.append("[FAILED] Kết thúc danh sách bước mà chưa đạt trạng thái DONE.")
        return self.state


def main() -> None:
    print("=== Kịch bản 1: Hoàn thành hợp lệ trong giới hạn ===")
    gov1 = ExecutionGovernor(max_loops=5, token_budget=8192)
    res1 = gov1.run_task([
        ("SummaryAgent", 1200, True),
        ("DrugInteractionAgent", 900, True),
        ("DONE", 400, True),
    ])
    print("Trạng thái:", res1.value)
    for line in gov1.audit_trail:
        print(" ", line)

    print("\n=== Kịch bản 2: Tool lỗi liên tục -> Bị chặn bởi MAX_GOVERNOR_LOOPS ===")
    gov2 = ExecutionGovernor(max_loops=5, token_budget=8192)
    res2 = gov2.run_task([("DrugInteractionAgent", 800, False)] * 7)
    print("Trạng thái:", res2.value)
    for line in gov2.audit_trail:
        print(" ", line)

    print("\n=== Kịch bản 3: Vượt TOKEN_BUDGET ===")
    gov3 = ExecutionGovernor(max_loops=5, token_budget=4000)
    res3 = gov3.run_task([
        ("SummaryAgent", 2500, True),
        ("DataAnalysisAgent", 2000, True),
    ])
    print("Trạng thái:", res3.value)
    for line in gov3.audit_trail:
        print(" ", line)


if __name__ == "__main__":
    main()
