'''
Universidad de La Laguna
Escuela Superior de Ingeniería y Tecnología
Grado en Ingeniería Informática
Sistemas Inteligentes
Curso: 4o
Autores: Candela, Andrés y Érika
'''

from dataclasses import replace
from pathlib import Path

from fav.models import Garment
from fav.storage.database import Database


class WardrobeRepository:
    """Persists and retrieves the garments of each user."""

    def __init__(self, database: Database, images_directory: Path):
        """Initializes the repository.

        Args:
            database: Database used for persistence.
            images_directory: Folder where the garment images live. Stored paths are
                resolved against it, so a database created on another machine still works.
        """
        self._database = database
        self._images_directory = images_directory

    def add(self, garment: Garment) -> int:
        """Stores a new garment.

        Args:
            garment: Garment to store.

        Returns:
            The id assigned to the garment.
        """
        return self._database.execute(
            "INSERT INTO garments (user_id, category, garment_type, color, pattern,"
            " material, warmth, formality, image_path) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (garment.user_id, garment.category, garment.garment_type, garment.color,
             garment.pattern, garment.material, garment.warmth, garment.formality,
             garment.image_path))

    def list_by_user(self, user_id: str) -> list:
        """Lists every garment owned by a user.

        Args:
            user_id: Owner of the wardrobe.

        Returns:
            A list of Garment objects.
        """
        rows = self._database.fetch_all(
            "SELECT * FROM garments WHERE user_id = ? ORDER BY garment_id", (user_id,))
        garments = [Garment(**row) for row in rows]
        return [replace(garment, image_path=str(self._images_directory / Path(garment.image_path.replace("\\", "/")).name))
                for garment in garments]

    def delete(self, garment_id: int) -> None:
        """Removes a garment from the wardrobe.

        Args:
            garment_id: Id of the garment to remove.
        """
        self._database.execute("DELETE FROM garments WHERE garment_id = ?", (garment_id,))
