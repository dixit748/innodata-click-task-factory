import json
import shutil
import subprocess
from pathlib import Path

def validate_all_tasks(repo_dir: Path, tasks_root: Path, log_dir: Path):
    log_dir.mkdir(parents=True, exist_ok=True)
    report = []

    for task_dir in sorted(tasks_root.iterdir()):
        if not task_dir.is_dir():
            continue

        print(f"\n--- Validating {task_dir.name} ---")
        # Reset repo to clean state
        subprocess.run(["git", "reset", "--hard"], cwd=repo_dir, check=True)
        subprocess.run(["git", "clean", "-fd"], cwd=repo_dir, check=True)

        test_files = list((task_dir / "tests").glob("test_*.py"))
        if not test_files:
            continue
        test_file = test_files[0]
        dest_test = repo_dir / "tests" / test_file.name
        shutil.copy(test_file, dest_test)

        # 1. Baseline (nop) check: New test MUST FAIL, existing MUST PASS
        nop_res = subprocess.run(
            ["pytest", f"tests/{test_file.name}"],
            cwd=repo_dir, capture_output=True, text=True
        )
        nop_passed = (nop_res.returncode != 0)  # Expected to fail

        # 2. Oracle check: Apply patch -> ALL tests MUST PASS
        patch_file = (task_dir / "solution" / "fix.patch").resolve()
        apply_res = subprocess.run(
            ["git", "apply", str(patch_file)],
            cwd=repo_dir, capture_output=True, text=True
        )

        oracle_res = subprocess.run(
            ["pytest", f"tests/{test_file.name}", "tests/test_basic.py"],
            cwd=repo_dir, capture_output=True, text=True
        )
        oracle_passed = (apply_res.returncode == 0 and oracle_res.returncode == 0)

        entry = {
            "task": task_dir.name,
            "nop_reward": 0.0 if nop_passed else "INVALID_NOP",
            "oracle_reward": 1.0 if oracle_passed else 0.0,
            "patch_applied": apply_res.returncode == 0,
            "oracle_stdout": oracle_res.stdout[-500:]
        }
        report.append(entry)
        print(f"NOP Valid: {nop_passed} | ORACLE Valid: {oracle_passed}")

    # Clean up repo after validation
    subprocess.run(["git", "reset", "--hard"], cwd=repo_dir, check=True)
    subprocess.run(["git", "clean", "-fd"], cwd=repo_dir, check=True)

    (log_dir / "validation_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nSaved full validation report to {log_dir / 'validation_report.json'}")

if __name__ == "__main__":
    validate_all_tasks(Path("./click_repo"), Path("./output_tasks"), Path("./validation_logs"))