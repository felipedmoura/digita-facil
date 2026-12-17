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


def test_history_dedupes_and_caps():
    cfg = AppConfig()
    for i in range(15):
        cfg.add_history(f"texto {i}")
    cfg.add_history("texto 3")
    assert cfg.history[0] == "texto 3"
    assert len(cfg.history) == 10
    assert cfg.history.count("texto 3") == 1


def test_history_ignores_blank_and_huge():
    cfg = AppConfig()
    cfg.add_history("   \n")
    cfg.add_history("x" * 200_000)
    assert cfg.history == []


def test_history_sanitized_on_load(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"history": ["ok", 3, None, "outro"]}), encoding="utf-8")
    assert load_config(path).history == ["ok", "outro"]
