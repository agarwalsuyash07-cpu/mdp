from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ParameterConfig(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite+aiosqlite:///./aqualens.db"
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    sim_tick_hz: float = 1.0
    sim_anomaly_prob: float = 0.03
    ml_models_dir: str = "app/ml/models"

    # WQI weights (must sum to 1.0, enforced at startup)
    weight_ph: float = 0.30
    weight_turbidity: float = 0.25
    weight_tds: float = 0.25
    weight_temperature: float = 0.20

    # Safe ranges [low, high]
    ph_safe: tuple[float, float] = (6.5, 8.5)
    ph_ideal: tuple[float, float] = (6.8, 7.5)
    turbidity_safe: tuple[float, float] = (0.0, 5.0)
    turbidity_ideal: tuple[float, float] = (0.0, 1.0)
    tds_safe: tuple[float, float] = (0.0, 500.0)
    tds_ideal: tuple[float, float] = (50.0, 300.0)
    temperature_safe: tuple[float, float] = (5.0, 30.0)
    temperature_ideal: tuple[float, float] = (15.0, 25.0)


settings = ParameterConfig()
