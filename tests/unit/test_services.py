"""Unit: transformación de transacciones (reglas de negocio puras)."""

import pytest

from aiplatform.schemas import TransactionIn
from aiplatform.services import HIGH_VALUE_THRESHOLD_ARS, USD_TO_ARS, transform_transaction


def _tx(**kw) -> TransactionIn:
    base = dict(amount=100.0, currency="ARS", type="credit")
    base.update(kw)
    return TransactionIn(**base)


class TestNormalizacion:
    def test_ars_se_mantiene(self):
        assert transform_transaction(_tx(amount=5000, currency="ARS")).amount_ars == 5000

    def test_usd_se_convierte(self):
        assert transform_transaction(_tx(amount=10, currency="USD")).amount_ars == 10 * USD_TO_ARS


class TestSigno:
    def test_credito_suma(self):
        assert transform_transaction(_tx(type="credit")).signed_amount_ars > 0

    def test_debito_resta(self):
        assert transform_transaction(_tx(type="debit")).signed_amount_ars < 0


class TestHighValue:
    def test_flag_en_umbral(self):
        out = transform_transaction(_tx(amount=HIGH_VALUE_THRESHOLD_ARS, currency="ARS"))
        assert out.is_high_value is True


class TestValidaciones:
    @pytest.mark.parametrize(
        "kw",
        [dict(currency="BTC"), dict(type="transfer"), dict(amount=-1), dict(amount=0)],
    )
    def test_entradas_invalidas_lanzan(self, kw):
        with pytest.raises(ValueError):
            transform_transaction(_tx(**kw))
