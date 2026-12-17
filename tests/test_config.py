import json

from digita_facil.config import AppConfig, config_path, load_config, save_config


def test_roundtrip(tmp_path):
    path = tmp_path / "config.json"
    cfg = AppConfig(countdown=9, theme="dark", draft="olá ✓")
    cfg.typing.delay_ms = 77
    cfg.typing.skip_indent = True
    save_config(cfg, path)
    loaded = load_config(path)
    assert loaded == cfg


def test_missing_file_returns_defaults(tmp_path):
    assert load_config(tmp_path / "nao-existe.json") == AppConfig()


def test_corrupted_file_returns_defaults(tmp_path):
    path = tmp_path / "config.json"
    path.write_text("{ isso não é json", encoding="utf-8")
    assert load_config(path) == AppConfig()


def test_ignores_unknown_keys_and_wrong_types(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({
        "countdown": "dez",        # tipo errado
        "theme": "dark",
        "algo_novo": 1,            # chave desconhecida
        "typing": {"delay_ms": True, "humanize": False, "x": 2},
    }), encoding="utf-8")
    cfg = load_config(path)
    assert cfg.countdown == AppConfig().countdown
    assert cfg.theme == "dark"
    assert cfg.typing.delay_ms == AppConfig().typing.delay_ms
    assert cfg.typing.humanize is False


def test_env_var_overrides_location(tmp_path, monkeypatch):
    monkeypatch.setenv("DIGITA_FACIL_HOME", str(tmp_path))
    assert config_path() == tmp_path / "config.json"


def test_save_is_atomic(tmp_path):
    path = tmp_path / "sub" / "config.json"
    save_config(AppConfig(), path)
    assert path.exists() and not path.with_suffix(".tmp").exists()
