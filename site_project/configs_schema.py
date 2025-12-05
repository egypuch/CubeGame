from dataclasses import dataclass
from typing import List


@dataclass(slots=True)
class DjangoConfig:
    debug: bool
    allowed_hosts: List[str]
    language_code: str
    time_zone: str
    secret_key: str


@dataclass(slots=True)
class DatabaseConfig:
    engine: str
    name: str


@dataclass(slots=True)
class LoggingConfig:
    level: str
    file_name: str


@dataclass(slots=True)
class StaticConfig:
    url: str
    root: str


@dataclass(slots=True)
class MediaConfig:
    url: str
    root: str


@dataclass(slots=True)
class AppConfig:
    django: DjangoConfig
    database: DatabaseConfig
    logging: LoggingConfig
    static: StaticConfig
    media: MediaConfig