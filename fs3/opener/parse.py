from attrs import define, field
from urllib.parse import parse_qs, unquote
import re


@define(frozen=True)
class ParseResult:
    protocol: str
    resource: str
    username: str | None = None
    password: str | None = None
    params: dict[str, str] = field(factory=dict)
    path: str | None = None


_RE_FS_URL = re.compile(
    r"""
    ^
    (?P<protocol>.*?)  # Протокол (osfs, s3, и т.д.)
    :\/\/              # Разделитель ://

    (?:
        (?:(?P<credentials>.*?)@(?P<url_with_creds>.*?)) # С логином/паролем
        |(?P<url_simple>.*?)                            # Без них
    )

    (?:
        !(?P<path>.*)$ # Внутренний путь после '!'
    )?                 # Опционально
    $
    """,
    re.VERBOSE,
)


def parse_fs_url(fs_url: str) -> ParseResult:
    match = _RE_FS_URL.match(fs_url)
    if not match:
        raise ValueError(f"Invalid FS URL: {fs_url!r}")
    
    parts = match.groupdict()
    username: str | None = None
    password: str | None = None
    raw_resource: str
    
    if parts['credentials']:
        username, sep, password = parts['credentials'].partition(":")
        username = unquote(username)
        password = unquote(password) if sep else None
        raw_resource = parts['url_with_creds']
    else:
        raw_resource = parts['url_simple']
    
    resource, has_qs, qs = raw_resource.partition("?")
    params = {}
    if has_qs:
        params = {k: unquote(v[0]) for k, v in parse_qs(qs, keep_blank_values=True).items()}
    
    return ParseResult(
        protocol=parts['protocol'],
        username=username,
        password=password,
        resource=unquote(resource),
        params=params,
        path=parts['path']
    )