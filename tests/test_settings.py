import pytest

from flimkit import plugins
from flimkit.plugins import registry
from flimkit.utils import config_manager

import flimkit_bridge as bridge

pytestmark = pytest.mark.skipif(bridge.register_setting is None,
                                reason='this FLIMKit has no plugin settings')


class Config:

    def __init__(self, values):
        self.values = values

    def get(self, key, default=None):
        return self.values.get(key, default)


@pytest.fixture
def fresh(monkeypatch):
    monkeypatch.setattr(config_manager.cfg, '_global', {})
    monkeypatch.setattr(config_manager.cfg, '_project', {})
    monkeypatch.setattr(config_manager.cfg, 'save', lambda: None)

    def register(values=None):
        monkeypatch.setattr(bridge, 'plugin_config', lambda name: Config(values or {}))
        registry._settings.pop(bridge.PORT_SETTING, None)
        bridge.register_settings()
    register()
    yield register
    registry._settings.pop(bridge.PORT_SETTING, None)


def test_the_port_defaults_to_8765(fresh):
    assert plugins.get_setting(bridge.PORT_SETTING) == 8765
    assert bridge._port() == 8765


def test_the_port_setting_is_used(fresh):
    plugins.set_setting(bridge.PORT_SETTING, 18765)
    assert bridge._port() == 18765


def test_an_existing_config_port_becomes_the_default(fresh):
    fresh({'port': 9876})
    assert plugins.get_setting(bridge.PORT_SETTING) == 9876
    assert bridge._port() == 9876


def test_a_bad_config_port_falls_back_to_8765(fresh):
    fresh({'port': 'x'})
    assert bridge._port() == 8765


def test_startup_listens_on_the_setting(fresh, monkeypatch):
    seen = []
    monkeypatch.setattr(bridge, '_start_server', lambda app, port: seen.append(port))
    monkeypatch.setitem(bridge._state, 'server', None)
    plugins.set_setting(bridge.PORT_SETTING, 18766)
    bridge.start_bridge(object())
    assert seen == [18766]
