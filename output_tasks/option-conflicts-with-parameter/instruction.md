# Add conflicts_with parameter and validation to click.Option

Add a `conflicts_with` parameter to `click.Option` (accessible via `@click.option(...)`) to enforce mutual exclusivity between options or parameters.

### Requirements:
1. **`conflicts_with` parameter on `click.Option`**:
   - Accept `conflicts_with: Optional[Union[str, Iterable[str]]] = None` in `Option.__init__`.
   - If a string is provided (e.g., `conflicts_with="bar"`), store it on `self.conflicts_with` as a 1-tuple `("bar",)`.
   - If an iterable of strings is provided (e.g., `conflicts_with=["bar", "baz"]`), store it on `self.conflicts_with` as a tuple `("bar", "baz")`.
   - If `None` is provided or omitted, `self.conflicts_with` must be `None`.

2. **Validation Rule**:
   - Implement `validate_conflicts(self, ctx: Context) -> None` on `Parameter` (as a no-op) and override it on `Option`.
   - When parsing arguments in `Command.parse_args` (after all parameters are parsed and parameter sources are set, when `not ctx.resilient_parsing`), call `param.validate_conflicts(ctx)` for all parameters in `self.get_params(ctx)`.
   - If an option was provided by the user (its parameter source via `ctx.get_parameter_source(self.name)` is not `None` and not `ParameterSource.DEFAULT`):
     - For each target in `self.conflicts_with`, check whether the conflicting parameter was also provided by the user (its source is not `None` and not `ParameterSource.DEFAULT`).
     - Targets can match either a parameter name (e.g., `"bar"`) or an option string declared in `opts` (e.g., `"--bar"`). If the target is an option flag string, resolve it to the target parameter's name.
     - If the target and the current option are the same parameter, skip it.
     - If a conflicting parameter was also provided, raise `click.BadOptionUsage`:
       ```python
       raise BadOptionUsage(
           self.opts[0] if self.opts else self.name,
           _("Option '{name}' conflicts with '{target}'.").format(
               name=self.name, target=target_name
           ),
           ctx=ctx,
       )
       ```
   - Note that default values (`ParameterSource.DEFAULT`) must NOT trigger conflict errors, whereas user-provided command-line arguments and environment variables must.
