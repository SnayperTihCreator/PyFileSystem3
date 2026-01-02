from __future__ import annotations
import shutil
import tempfile
import pathlib

from .errors import OperationFailed
from .osfs import ModernOSFS


class ModernTempFS(ModernOSFS):
    """Временная ФС, которая самоликвидируется при закрытии."""
    
    def __init__(
            self,
            identifier: str = "modernfs-temp",
            temp_dir: str | None = None,
            auto_clean: bool = True,
            ignore_errors: bool = True
    ):
        self._identifier = identifier.replace("/", "-")
        self._auto_clean = auto_clean
        self._ignore_errors = ignore_errors
        
        self._temp_path = pathlib.Path(
            tempfile.mkdtemp(prefix=f"{self._identifier}-", dir=temp_dir)
        )
        super().__init__(self._temp_path)
    
    def clean(self) -> None:
        """Удаляет временную директорию и всё её содержимое."""
        if not self._temp_path.exists():
            return
        
        try:
            shutil.rmtree(self._temp_path)
        except Exception as e:
            if not self._ignore_errors:
                raise OperationFailed(f"Failed to clean TempFS: {e}")
    
    def close(self) -> None:
        if self.is_closed:
            return
        if self._auto_clean:
            self.clean()
        super().close()
    
    def __repr__(self) -> str:
        return f"ModernTempFS(path='{self._temp_path}')"