# External delegation

`agency/delegate_external.py` is the stable command-line entry point. It calls `cli.py` to validate the assignment and load the shared role brief.

The `adapters/` directory builds provider-specific commands. `command_code.py` selects print and plan or writable mode. `opencode.py` selects `run` and the plan agent when the role is read-only. `sandbox_macos.py` restricts file access for writable Command Code runs.

To add a provider, add an adapter with a `BINARY` name and `validate`, `build_command`, and `run` functions. Register it in `cli.py`, document its permission behavior in `agency/WORKFLOW.md`, and add a dispatch test in `scripts/test_delegate_external.py`. The default provider in `agency/PROJECT.md` stays `native` unless the project selects another provider.
