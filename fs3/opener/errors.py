class OpenerError(Exception):
    """Базовое исключение для всех ошибок, связанных с открытием ФС."""


class ParseError(OpenerError, ValueError):
    """Вызывается, если FS URL имеет некорректный формат."""
    
    def __init__(self, fs_url: str, message: str | None = None):
        self.fs_url = fs_url
        super().__init__(message or f"Could not parse FS URL: {fs_url!r}")


class UnsupportedProtocol(OpenerError):
    """Вызывается, если для указанного протокола не зарегистрирован Opener."""
    
    def __init__(self, protocol: str):
        self.protocol = protocol
        super().__init__(f"Protocol {protocol!r} is not supported. Is the plugin installed?")


class EntryPointError(OpenerError):
    """Вызывается при критической ошибке загрузки внешнего плагина (entry point)."""


class NotWriteable(OpenerError):
    """Вызывается, если запрошена ФС с правами на запись, но это невозможно."""


class CreateFailed(OpenerError):
    """Вызывается, если флаг create=True не смог создать ресурс."""
