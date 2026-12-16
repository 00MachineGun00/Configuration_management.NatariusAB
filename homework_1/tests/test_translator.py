"""Модульные тесты для транслятора конфигурационного языка."""

import pytest
import yaml
from lark.exceptions import LarkError
from src.main import translate
from src.transformer import ConfigError


def test_numbers_and_comments() -> None:
    """Проверяет разбор чисел с экспонентой и обоих видов комментариев."""
    src = """
    NB. Однострочный комментарий
    %{
       Многострочный
       комментарий
    %}
    begin
        pos := +1.5e2;
        neg := -3e-4;
        no_frac := 42E+1;
    end
    """
    res = yaml.safe_load(translate(src))
    assert res == {"pos": 150.0, "neg": -0.0003, "no_frac": 420.0}


def test_constants_and_nesting() -> None:
    """Проверяет объявление, подстановку констант и вложенные словари."""
    src = """
    (define base_val 1.0e3)
    (define sub_cfg begin
        limit := $(base_val);
        ratio := 2.5e-1;
    end)
    begin
        outer := $(sub_cfg);
        direct := $(base_val);
    end
    """
    res = yaml.safe_load(translate(src))
    assert res == {
        "outer": {"limit": 1000.0, "ratio": 0.25},
        "direct": 1000.0,
    }


def test_syntax_error() -> None:
    """Проверяет выброс исключения при синтаксической ошибке."""
    src = "begin broken := 123 end"
    with pytest.raises(LarkError):
        translate(src)


def test_undefined_constant_error() -> None:
    """Проверяет ошибку при обращении к необъявленной константе."""
    src = "begin val := $(missing); end"
    with pytest.raises(ConfigError):
        translate(src)


def test_domain_astrophysics() -> None:
    """Пример 1: конфигурация параметров орбитального телескопа."""
    src = """
    (define earth_mass 5.972e24)
    begin
        orbit_params := begin
            altitude_m := 5.4e5;
            central_mass_kg := $(earth_mass);
        end;
    end
    """
    res = yaml.safe_load(translate(src))
    assert res["orbit_params"]["central_mass_kg"] == 5.972e24


def test_domain_electronics() -> None:
    """Пример 2: конфигурация усилительного каскада."""
    src = """
    (define supply_v 1.2e1)
    begin
        stage_one := begin
            vcc := $(supply_v);
            resistor_ohm := 4.7e3;
            cap_f := 1.0e-6;
        end;
    end
    """
    res = yaml.safe_load(translate(src))
    assert res["stage_one"]["resistor_ohm"] == 4700.0
