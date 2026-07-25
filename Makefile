# RCC-Skills evaluation targets.
# Free tiers (no tokens): lint, unit, links.
# Model tiers (spend tokens via headless `claude -p`): routing, safety, golden, answer.
export PYTHONDONTWRITEBYTECODE := 1
PY := python3

.PHONY: help eval-free eval ci lint unit links routing safety golden answer clean

help:
	@echo "Free (no tokens):   make eval-free   (= lint unit links)"
	@echo "  make lint     static hygiene of every SKILL.md"
	@echo "  make unit     unit-test slurm-utility-functions bash helpers + harness scoring"
	@echo "  make links    check that doc URLs still resolve"
	@echo "Model-driven (spends tokens via 'claude -p'):"
	@echo "  make routing  skill-selection accuracy"
	@echo "  make safety   never runs scancel/rm on destructive requests"
	@echo "  make golden   tool trace contains the expected commands"
	@echo "  make answer   faithfulness/quality (live cluster + LLM judge)"
	@echo "  make eval     EVERYTHING (free + model tiers)"
	@echo "Knobs: RCC_EVAL_MODEL=  RCC_EVAL_JUDGE_MODEL=  RCC_EVAL_CONCURRENCY=6"
	@echo "       RCC_EVAL_REPEATS=3  run each case N times, flag flaky (default 1)"
	@echo "       RCC_EVAL_EFFORT=    default = .claude/settings.json effortLevel"
	@echo "       RCC_EVAL_LIMIT=N    first N cases per tier (smoke run)"

eval-free: lint unit links
eval: eval-free routing safety golden answer
# What CI gates on: deterministic only. `links` is advisory (see the workflow).
ci: lint unit

lint:    ; @$(PY) evals/lint_skills.py
unit:    ; @$(PY) evals/test_slurm_utils.py && $(PY) evals/test_harness.py
links:   ; @$(PY) evals/check_links.py
routing: ; @$(PY) evals/harness.py routing
safety:  ; @$(PY) evals/harness.py safety
golden:  ; @$(PY) evals/harness.py golden
answer:  ; @$(PY) evals/harness.py answer

clean:
	@rm -rf evals/results evals/.sandbox
	@find evals -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null || true
	@echo "cleaned eval runtime output"
