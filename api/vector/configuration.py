from dataclasses import dataclass

SUPPORTED_VECTOR_STORES = frozenset({"numpy", "pgvector"})


def is_supported_vector_store(implementation: str) -> bool:
    return implementation in SUPPORTED_VECTOR_STORES


def create_storage_identifier(implementation: str, prefix: str) -> str:
    if implementation == "numpy":
        return f"{prefix}.npz"
    if implementation == "pgvector":
        return prefix
    raise ValueError(
        f"Nepodržana implementacija vektorske pohrane: {implementation!r}."
    )


@dataclass(frozen=True)
class VectorStoreConfiguration:
    implementation: str
    storage_identifier: str
