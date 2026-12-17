# S2-14: Test dual-modality uploads, consent gate, file rules, corrupt files
# Re-exports the shared Sprint 1 fixtures for this sprint's tests.
import importlib.util
import os

_path = os.path.join(os.path.dirname(__file__), "..", "..", "sprint-1", "qa_tests", "conftest.py")
_spec = importlib.util.spec_from_file_location("shared_qa_conftest", _path)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
globals().update({k: getattr(_mod, k) for k in dir(_mod) if not k.startswith("__")})
