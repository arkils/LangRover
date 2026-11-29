# 001 repo foundation

- Spec: specs/features/001-repo-foundation/spec.md
- Status: done

## Steps

1. Write `specs/system/` from the current code, plus `specs/README.md` and `tasks/README.md`.
2. Add `.cursor/rules/` for the spec workflow, the repo map, and Python conventions.
3. Move packages under `src/langrover/`, firmware under `firmware/esp32/`, and scripts under `scripts/`.
4. Rewrite imports to `langrover.*`. Entry point is `python -m langrover`.
5. Replace root markdown with `README.md` and `docs/` procedures. Point `.github/copilot-instructions.md` at the spec workflow.
6. Align `pyproject.toml`, `requirements.txt`, and `.env.example`.
7. Convert `test_full_robot.py` into pytest modules.
8. Install the package editable and run pytest. Fill `test-record.md`.

## Files

- `src/langrover/**` — moved packages plus `app.py` and `__main__.py`
- `firmware/esp32/**` — moved sketch
- `scripts/**` — setup, run, cleanup, test
- `tests/**` — pytest
- `docs/**`, `README.md`, `specs/**`, `tasks/**`, `.cursor/rules/**`
- `pyproject.toml`, `requirements.txt`, `.env.example`, `.gitignore`

## Risks

- Import paths and `python main.py` in scripts will break if a caller is missed.
- `Config` reads environment variables at class definition time. Tests must not assume a later `os.environ` change is visible without reloading the module.
- Editable install needs the `src` layout declared in `pyproject.toml` or imports fail.
- GPIO duration math, prompt text, and serial JSON must stay byte-for-byte in behavior. This task only moves files and packaging.
