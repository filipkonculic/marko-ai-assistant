from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import numpy as np
from django.test import SimpleTestCase

from vector.numpy import NumpyVectorStore


class NumpyVectorStoreTests(SimpleTestCase):
    def test_replace_reload_filter_and_rank_vectors(self):
        first, second, third = uuid4(), uuid4(), uuid4()
        with TemporaryDirectory() as directory:
            path = Path(directory) / "index.npz"
            NumpyVectorStore(path).replace(
                [first, second, third],
                np.asarray([[1.0, 0.0], [0.8, 0.2], [0.0, 1.0]]),
            )

            results = NumpyVectorStore(path).search(
                np.asarray([1.0, 0.0]),
                top_k=2,
                min_score=0.5,
                allowed_chunk_ids={second, third},
            )

            self.assertEqual([result.chunk_id for result in results], [second])

    def test_replace_rejects_mismatched_vectors(self):
        with TemporaryDirectory() as directory:
            store = NumpyVectorStore(Path(directory) / "index.npz")

            with self.assertRaises(ValueError):
                store.replace([uuid4()], np.asarray([[1.0], [2.0]]))

    def test_delete_removes_persisted_index(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "index.npz"
            store = NumpyVectorStore(path)
            store.replace([uuid4()], np.asarray([[1.0]]))

            store.delete()

            self.assertFalse(path.exists())

    def test_search_rejects_missing_index(self):
        with TemporaryDirectory() as directory:
            store = NumpyVectorStore(Path(directory) / "missing.npz")

            with self.assertRaises(RuntimeError):
                store.search(np.asarray([1.0]), 1, None, {uuid4()})

    def test_equal_scores_are_ordered_by_chunk_identifier(self):
        first, second = sorted((uuid4(), uuid4()), key=str)
        with TemporaryDirectory() as directory:
            store = NumpyVectorStore(Path(directory) / "index.npz")
            store.replace([second, first], np.asarray([[1.0], [1.0]]))

            results = store.search(
                np.asarray([1.0]),
                2,
                None,
                {first, second},
            )

            self.assertEqual([result.chunk_id for result in results], [first, second])
