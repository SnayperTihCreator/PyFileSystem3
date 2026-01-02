from __future__ import annotations
import functools
from typing import Any, TypeVar, Callable, ParamSpec

P = ParamSpec("P")
R = TypeVar("R")


class FSError(Exception):
    """Базовое исключение для ModernFS."""
    default_message = "Unspecified error"
    
    def __init__(self, msg: str | None = None, **kwargs: Any) -> None:
        self._msg = msg or self.default_message
        self.kwargs = kwargs
        # Сохраняем атрибуты из kwargs прямо в объект для удобства
        for key, value in kwargs.items():
            setattr(self, key, value)
        super().__init__(self._msg.format(**kwargs) if kwargs else self._msg)
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({str(self)!r})"


# --- Ошибки путей ---

class PathError(FSError):
    """Базовое исключение для ошибок в строке пути."""
    default_message = "path '{path}' is invalid"


class NoSysPath(PathError):
    default_message = "path '{path}' does not map to the local filesystem"


class NoURL(PathError):
    default_message = "path '{path}' has no '{purpose}' URL"


class InvalidPath(PathError):
    default_message = "path '{path}' is invalid on this filesystem"


# --- Ошибки операций ---

class OperationFailed(FSError):
    """Специфическая операция не удалась."""
    default_message = "operation failed, {details}"
    
    def __init__(self, msg: str | None = None, exc: Exception | None = None, **kwargs: Any) -> None:
        kwargs.setdefault("details", str(exc) if exc else "")
        self.exc = exc
        super().__init__(msg, **kwargs)


class PermissionDenied(OperationFailed):
    default_message = "permission denied {path}"


class RemoteConnectionError(OperationFailed):
    default_message = "remote connection error: {details}"


class Unsupported(OperationFailed):
    default_message = "not supported: {details}"

class ResourceError(FSError):
    """Ошибка, связанная с конкретным ресурсом (файлом или папкой)."""
    default_message = "failed on path {path}"


class ResourceNotFound(ResourceError):
    default_message = "resource '{path}' not found"


class ResourceReadOnly(ResourceError):
    default_message = "resource '{path}' is read only"


class FileExists(ResourceError):
    default_message = "resource '{path}' exists"


class FileExpected(ResourceError):
    default_message = "path '{path}' should be a file"


class DirectoryExpected(ResourceError):
    default_message = "path '{path}' should be a directory"


class DirectoryNotEmpty(ResourceError):
    default_message = "directory '{path}' is not empty"


# --- Хелперы ---

class CreateFailed(FSError):
    """Исключение при создании инстанса ФС."""
    default_message = "unable to create filesystem: {details}"
    
    @classmethod
    def catch_all(cls, func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if isinstance(e, cls): raise
                raise cls(details=str(e)) from e
        
        return wrapper
