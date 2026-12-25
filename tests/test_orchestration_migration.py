from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run_python(code: str, tmp_path: Path) -> dict[str, object]:
    env = os.environ.copy()
    env["AIRFLOW_HOME"] = str(tmp_path / "airflow")
    env["PYTHONPATH"] = str(ROOT)
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    output = proc.stdout + proc.stderr
    assert proc.returncode == 0, output
    result_lines = [line for line in proc.stdout.splitlines() if line.startswith("RESULT:")]
    assert result_lines, output
    return json.loads(result_lines[-1].removeprefix("RESULT:"))


def test_airflow_dag_imports_with_standard_python_operator(tmp_path):
    code = """
import importlib.metadata
import importlib.util
import json
from pathlib import Path

dag_path = Path("orchestration/airflow/dags/kegg_ingestion.py").resolve()
spec = importlib.util.spec_from_file_location("kegg_ingestion_dag", dag_path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
dag = module.dag
task = dag.task_dict["ingest_kegg_pathway"]
print("RESULT:" + json.dumps({
    "dag_id": dag.dag_id,
    "task_ids": sorted(dag.task_ids),
    "task_module": type(task).__module__,
    "airflow_version": importlib.metadata.version("apache-airflow"),
}))
"""
    env = os.environ.copy()
    env["AIRFLOW_HOME"] = str(tmp_path / "airflow")
    env["PYTHONPATH"] = str(ROOT)
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    output = proc.stdout + proc.stderr
    assert proc.returncode == 0, output
    assert "DeprecatedImportWarning" not in output
    result_lines = [line for line in proc.stdout.splitlines() if line.startswith("RESULT:")]
    assert result_lines, output
    result = json.loads(result_lines[-1].removeprefix("RESULT:"))
    assert result == {
        "dag_id": "kegg_ingestion",
        "task_ids": ["ingest_kegg_pathway"],
        "task_module": "airflow.providers.standard.operators.python",
        "airflow_version": "3.4.1",
    }
