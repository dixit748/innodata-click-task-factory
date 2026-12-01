# Add mutually_exclusive_with parameter and validation rule to Option

Add support for mutually exclusive options in Click.

Specifically, extend `click.Option` and the `@click.option` decorator with a new parameter:
`mutually_exclusive_with: t.Optional[t.Union[str, t.Sequence[str]]] = None`

Requirements:
1. **Initialization**:
   - Store `self.mutually_exclusive_with` as a tuple of strings.
   - If `mutually_exclusive_with` is `None`, store `()`.
   - If passed as a single string, wrap it as a single-element tuple `(mutually_exclusive_with,)`.
   - If passed as a sequence, convert it to a tuple: `tuple(mutually_exclusive_with)`.

2. **Validation Rule**:
   - When an option with `mutually_exclusive_with` is provided (via command line, environment variable, or `default_map`), validate that none of the options specified in `mutually_exclusive_with` were also provided.
   - Conflicting options may be referenced by parameter name (e.g., `"banana"` or `"banana_split"`) or by flag name (e.g., `"--banana"`, `"--banana-split"`, or `"-b"`).
   - Conflicting options are considered provided if they were supplied via command line arguments, environment variables, or `default_map`. Importantly, default values on conflicting options (from `default=...`) must **not** trigger a mutual exclusion error if the user did not actually supply that option.
   - If a conflict is detected, raise `click.UsageError(f"Option '{self_hint}' is mutually exclusive with '{other_hint}'.", ctx=ctx)`. `self_hint` and `other_hint` should prefer the long option flag (starting with `--`) if available, falling back to the first flag in `opts`, or the normalized option flag `--<name>`.

3. **Prompt Interaction**:
   - If an option has `prompt=True` (or a prompt string) and specifies `mutually_exclusive_with`, interactive prompting for that option should be skipped if any mutually exclusive option has already been provided.
