import os
import random
import re
import subprocess
import time
from pathlib import Path
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel


class HarborTaskSpec(BaseModel):
    task_slug: str
    title: str
    instruction: str
    fix_patch: str
    test_filename: str
    test_code: str


TASK_AXES = [
    "New Option Parameter & Validation Rule",
    "Custom Click Parameter Type Conversion",
    "Context Propagation & Error Handling",
    "Command Group & Subcommand Behavior",
    "Prompt / Echo / Formatting Edge Case",
]


def get_repo_context(repo_dir: Path) -> tuple[str, list[str]]:
    commit_hash = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=repo_dir, text=True
    ).strip()

    collected = subprocess.check_output(
        [
            "pytest",
            "-W",
            "ignore::pytest.PytestRemovedIn10Warning",
            "tests/test_basic.py",
            "--collect-only",
            "-q",
        ],
        cwd=repo_dir,
        text=True,
    ).splitlines()
    pass_to_pass = [line.strip() for line in collected if "::" in line][:15]
    return commit_hash, pass_to_pass


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return slug[:50] or "click-task"


def resolve_model_name(client: genai.Client) -> str:
    env_model = os.environ.get("GEMINI_MODEL", "").strip()
    if env_model:
        return env_model

    preferred = [
        "gemini-3.8-flash",
        "gemini-3.1-pro-preview",
        "gemini-2.5-flash",
        "gemini-2.5-pro",
    ]
    available: list[str] = []
    try:
        for m in client.models.list():
            name = getattr(m, "name", "") or ""
            short_name = name.replace("models/", "")
            if short_name:
                available.append(short_name)
    except Exception:
        return "gemini-3.8-flash"

    for p in preferred:
        if p in available:
            return p

    for name in available:
        if "gemini" in name and ("flash" in name or "pro" in name):
            return name

    return "gemini-3.8-flash"


def generate_task_spec(client: genai.Client, commit_hash: str, axis: str) -> HarborTaskSpec:
    model_name = resolve_model_name(client)
    prompt = f"""
You are designing a benchmark coding task for repository `pallets/click` at commit `{commit_hash}`.
Focus area: {axis}.

Return a valid JSON object matching the schema with:
- task_slug: short kebab-case slug
- title: concise task title
- instruction: clear problem description for a software engineer
- fix_patch: valid unified `git diff` patch (starting with `diff --git a/... b/...`) that can be applied with `git apply` on `pallets/click` at `{commit_hash}`
- test_filename: a pytest file name starting with `test_` and ending with `.py` (for example `test_generated_task.py`)
- test_code: valid pytest test functions testing the expected behavior
"""
    max_attempts = 10
    for attempt in range(1, max_attempts + 1):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=HarborTaskSpec,
                    temperature=0.3,
                ),
            )
            if response.parsed is not None:
                return response.parsed
            return HarborTaskSpec.model_validate_json(response.text)
        except APIError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < max_attempts:
                wait_seconds = min(35, 3 * attempt) + random.uniform(1.0, 3.0)
                print(
                    f"Model {model_name} returned {exc.code} (attempt {attempt}/{max_attempts}). "
                    f"Retrying in {wait_seconds:.1f}s..."
                )
                time.sleep(wait_seconds)
                continue
            raise

    raise RuntimeError(f"Failed to generate task spec with model {model_name}.")


def build_harbor_package(
    client: genai.Client,
    out_root: Path,
    axis: str,
    commit_hash: str,
    pass_to_pass: list[str],
) -> Path:
    axis_slug = slugify(axis)
    existing = [p for p in out_root.iterdir() if p.is_dir() and axis_slug[:20] in p.name]
    if existing:
        return existing[0]

    spec = generate_task_spec(client, commit_hash, axis)

    slug = slugify(spec.task_slug or spec.title)
    task_dir = out_root / slug
    if task_dir.exists():
        return task_dir

    (task_dir / "solution").mkdir(parents=True, exist_ok=True)
    (task_dir / "tests").mkdir(parents=True, exist_ok=True)
    (task_dir / "environment").mkdir(parents=True, exist_ok=True)

    (task_dir / "instruction.md").write_text(
        f"# {spec.title}\n\n{spec.instruction.strip()}\n",
        encoding="utf-8",
    )

    patch_text = spec.fix_patch.strip() + "\n"
    (task_dir / "solution" / "fix.patch").write_text(patch_text, encoding="utf-8")
    (task_dir / "solution" / "solve.sh").write_text(
        "#!/bin/bash\nset -e\ngit apply /solution/fix.patch\n",
        encoding="utf-8",
    )

    test_name = spec.test_filename.strip()
    if not test_name.startswith("test_"):
        test_name = f"test_{test_name}"
    if not test_name.endswith(".py"):
        test_name = f"{test_name}.py"

    (task_dir / "tests" / test_name).write_text(
        spec.test_code.strip() + "\n",
        encoding="utf-8",
    )

    (task_dir / "tests" / "test.sh").write_text(
        f"#!/bin/bash\npytest -W ignore::pytest.PytestRemovedIn10Warning tests/{test_name} tests/test_basic.py\n",
        encoding="utf-8",
    )

    (task_dir / "environment" / "Dockerfile").write_text(
        f"""FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
RUN git clone https://github.com/pallets/click.git . && git checkout {commit_hash}
RUN pip install --no-cache-dir -e . pytest
""",
        encoding="utf-8",
    )

    pass_to_pass_lines = "\n".join(f'  "{node}",' for node in pass_to_pass)
    (task_dir / "task.toml").write_text(
        f"""version = "1.0"

[metadata]
title = "{spec.title.replace('"', "'")}"
repo = "pallets/click"
commit = "{commit_hash}"
axis = "{axis.replace('"', "'")}"

[verification]
pass_to_pass = [
{pass_to_pass_lines}
]
""",
        encoding="utf-8",
    )

    return task_dir


def main() -> None:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable is not set.")

    base_dir = Path(__file__).resolve().parent
    repo = base_dir / "click_repo"
    out = base_dir / "output_tasks"
    out.mkdir(parents=True, exist_ok=True)

    client = genai.Client(api_key=api_key)
    commit_hash, pass_to_pass = get_repo_context(repo)

    for axis in TASK_AXES:
        print(f"Generating task for: {axis}...")
        task_path = build_harbor_package(client, out, axis, commit_hash, pass_to_pass)
        print(f"Task package ready at: {task_path}")


if __name__ == "__main__":
    main()