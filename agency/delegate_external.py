"""Run one explicitly selected AI Agency role assignment in an external CLI."""

if __package__:
    from .delegation.cli import main
else:
    from delegation.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
