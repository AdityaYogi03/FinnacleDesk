# Execution Plan Checklist - Module 3b

Checking against `checklists/module-3b.md` Execution plan section:

## ✅ **Must** Only `guard.py` and `agent.py` change (plus any extra test file of your own)
**Evidence:** Execution plan "Files to Change" section lists only guard.py and agent.py. "What We Will NOT Do" explicitly states no new files created and no modification of given files.

## ✅ **Must** The given files and the locked test file `tests/test_module3b.py` are not changed
**Evidence:** "What We Will NOT Do" section states: "❌ Modify given files (mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py)"

## ✅ **Should** Conversation memory, questions back and an allow-list are not built (they are in the full build only)
**Evidence:** "What We Will NOT Do" section explicitly lists:
- ❌ Build conversation memory (mentioned as "in the full build")
- ❌ Implement questions back to the user (not in this module)
- ❌ Create YAML allow-list for authorized access (future feature)

## Summary
All 3 checklist items for Execution plan are covered. The plan clearly identifies:
- What changes (2 files)
- What doesn't change (given files, locked tests)
- What's out of scope (memory, questions, allow-list)
- Order of implementation (guard first, then agent)
- Tests to run (unit and manual)
- Risks and mitigations

**Status:** PASS - Ready for student approval
