import contextlib
import importlib.metadata
from typing import TYPE_CHECKING, Any

from .parse import parse_fs_url
from .errors import UnsupportedProtocol, EntryPointError

if TYPE_CHECKING:
    from ..base import ModernFS
    from .base import Opener


class Registry:
    """Реестр для управления плагинами (опенерми) файловых систем."""
    
    def __init__(self, default_opener: str = "osfs", load_extern: bool = False):
        self.default_opener = default_opener
        self.load_extern = load_extern
        self._protocols: dict[str, Opener] = {}
    
    def install(self, opener_factory: type[Opener] | Opener) -> Opener:
        """Регистрирует новый опенер. Можно использовать как декоратор."""
        opener = opener_factory() if isinstance(opener_factory, type) else opener_factory
        
        for protocol in opener.protocols:
            self._protocols[protocol] = opener
        return opener
    
    @property
    def protocols(self) -> list[str]:
        """Возвращает список всех доступных протоколов."""
        protocols = set(self._protocols.keys())
        if self.load_extern:
            # Используем современный API importlib
            eps = importlib.metadata.entry_points(group='fs.opener')
            protocols.update(ep.name for ep in eps)
        return sorted(list(protocols))
    
    def get_opener(self, protocol: str) -> Opener:
        """Ищет опенер для конкретного протокола."""
        protocol = protocol or self.default_opener
        
        # 1. Проверяем локальный кэш
        if protocol in self._protocols:
            return self._protocols[protocol]
        
        # 2. Ищем во внешних плагинах через entry_points
        if self.load_extern:
            eps = importlib.metadata.entry_points(group='fs.opener', name=protocol)
            for ep in eps:
                try:
                    opener_cls = ep.load()
                    opener_instance = opener_cls()
                    self.install(opener_instance)  # Кэшируем
                    return opener_instance
                except Exception as e:
                    raise EntryPointError(f"Failed to load plugin {protocol}: {e}")
        
        raise UnsupportedProtocol(f"Protocol '{protocol}' is not supported")
    
    def open_fs(
            self,
            fs_url: str | ModernFS,
            writeable: bool = False,
            create: bool = False,
            cwd: str = ".",
            default_protocol: str = "osfs",
    ) -> ModernFS:
        """Открывает ФС по URL."""
        from ..base import ModernFS
        
        if isinstance(fs_url, ModernFS):
            return fs_url
        
        # Если протокол не указан, добавляем дефолтный
        url = fs_url if "://" in fs_url else f"{default_protocol}://{fs_url}"
        
        parse_result = parse_fs_url(url)
        opener = self.get_opener(parse_result.protocol)
        
        return opener.open_fs(
            url,
            parse_result,
            writeable=writeable,
            create=create,
            cwd=cwd
        )
    
    @contextlib.contextmanager
    def manage_fs(self, fs_url: str | ModernFS, **kwargs: Any):
        """Контекстный менеджер для автоматического закрытия ФS."""
        fs = self.open_fs(fs_url, **kwargs)
        try:
            yield fs
        finally:
            fs.close()


# Глобальный экземпляр
registry = Registry(load_extern=True)
