# Research: Restore Guide Restrict Troubleshooting

## Decision 1: Escaping Backslashes in Python String Literals

- **Decision**: Use raw/escaped Python strings (`r"grep -vE '^\\(un)?restrict '"`) when building the Troubleshooting lines in `_build_restore_guide()`.
- **Rationale**: In a regular Python string literal, `'\\'` becomes a single `\` in the output, which would corrupt `^\\(un)?restrict ` into `^\(un)?restrict `. Using a raw string (`r"..."`) or `\\\\` guarantees the exact literal `^\\(un)?restrict ` appears in `restore_guide.txt`.
- **Alternatives Considered**: Stripping `\restrict` automatically during `pg_dump`. Rejected because the user requested keeping the original dump intact and documenting the troubleshooting steps in `restore_guide.txt`.
