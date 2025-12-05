from dynaconf import Dynaconf
from adaptix import Retort
from configs_schema import AppConfig
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "configs"

settings = Dynaconf(
    settings_files=[
        BASE_DIR / "configs.toml",
        BASE_DIR / "secrets.toml",
    ],
    merge_enabled=True,
)

retort = Retort()
config: AppConfig = retort.load(settings, AppConfig)