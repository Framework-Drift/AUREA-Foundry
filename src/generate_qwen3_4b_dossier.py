"""Generate the reviewed-source-bound first Phase-6 capability dossier."""

from __future__ import annotations

from pathlib import Path

from aurea_foundry.dossier import CAPABILITY_ID, generate_dossier


def main() -> int:
    repository_root = Path(__file__).resolve().parents[1]
    output_directory = repository_root / "dossiers" / CAPABILITY_ID
    dossier_path, manifest_path = generate_dossier(
        repository_root, output_directory
    )
    print(dossier_path.relative_to(repository_root).as_posix())
    print(manifest_path.relative_to(repository_root).as_posix())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
