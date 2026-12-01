TASK_AXES = [
    {
        "id": "01_cli_option_behavior",
        "axis": "New Option Parameter & Validation Rule",
        "target_file": "src/click/core.py",
        "prompt_directive": (
            "Add a new parameter on `click.Option` (e.g., `mutually_exclusive_with` or `required_if`) "
            "that enforces cross-option validation during `Context` parsing."
        ),
    },
    {
        "id": "02_param_type_coercion",
        "axis": "Custom ParamType & Error Formatting",
        "target_file": "src/click/types.py",
        "prompt_directive": (
            "Add a new `ParamType` feature or extend `Choice` with case-insensitive alias mapping "
            "and structured conversion diagnostics."
        ),
    },
    {
        "id": "03_context_lifecycle_hook",
        "axis": "Context State & Subcommand Propagation",
        "target_file": "src/click/core.py",
        "prompt_directive": (
            "Add a scoped context hook on `click.Context` allowing parent groups to attach "
            "cleanup callbacks or read-only shared metadata for subcommands."
        ),
    },
    {
        "id": "04_help_formatter_layout",
        "axis": "HelpFormatter Rendering & Filtering",
        "target_file": "src/click/formatting.py",
        "prompt_directive": (
            "Extend `HelpFormatter` to support option grouping headers or compact summary mode "
            "when rendering `--help` output."
        ),
    },
    {
        "id": "05_testing_runner_env",
        "axis": "CliRunner Isolation & Output Capture",
        "target_file": "src/click/testing.py",
        "prompt_directive": (
            "Enhance `CliRunner.invoke` with simulated terminal width (`term_width`) or "
            "structured execution timing metadata on `Result`."
        ),
    },
]