from typing import ClassVar

from platformdirs import PlatformDirs
from .osfs import ModernOSFS


class _AppFS(ModernOSFS):
    """Базовый класс для ФС специфичных для ОС директорий приложения."""
    app_dir_name: ClassVar[str]
    
    def __init__(
            self,
            appname: str,
            author: str | None = None,
            version: str | None = None,
            roaming: bool = False,
            create: bool = True,
    ):
        self.dirs = PlatformDirs(
            appname=appname,
            appauthor=author,
            version=version,
            roaming=roaming
        )
        
        target_path = getattr(self.dirs, self.app_dir_name)
        super().__init__(target_path, create=create)
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.dirs.appname!r})"


# Конкретные реализации теперь выглядят максимально лаконично
class UserDataFS(_AppFS):
    """ФС для данных пользователя (например, база данных SQLite)."""
    app_dir_name = "user_data_dir"


class UserConfigFS(_AppFS):
    """ФС для конфигурационных файлов."""
    app_dir_name = "user_config_dir"


class UserCacheFS(_AppFS):
    """ФС для временных файлов кэша."""
    app_dir_name = "user_cache_dir"


class UserLogFS(_AppFS):
    """ФС для логов приложения."""
    app_dir_name = "user_log_dir"


class SiteDataFS(_AppFS):
    """ФС для общих данных всех пользователей системы."""
    app_dir_name = "site_data_dir"
