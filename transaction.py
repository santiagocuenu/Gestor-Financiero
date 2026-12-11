from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation


TIPOS_VALIDOS = {"Ingreso", "Gasto"}
CENTAVOS = Decimal("0.01")
MONTO_MAXIMO = Decimal("9999999999.99")  # lo máximo que cabe en DECIMAL(12,2)


@dataclass(frozen=True)
class Transaccion:
    tipo: str
    monto: Decimal
    categoria: str
    fecha: datetime = field(default_factory=datetime.now)

    def __post_init__(self) -> None:
        if self.tipo not in TIPOS_VALIDOS:
            raise ValueError(f"Tipo inválido '{self.tipo}'. Debe ser: {TIPOS_VALIDOS}")

        monto = self._a_decimal(self.monto)
        if monto <= 0:
            raise ValueError(f"El monto debe ser mayor a cero. Recibido: {self.monto}")
        object.__setattr__(self, "monto", monto)

        if not self.categoria.strip():
            raise ValueError("La categoría no puede estar vacía.")
        categoria_normalizada = " ".join(self.categoria.split()).lower()
        object.__setattr__(self, "categoria", categoria_normalizada)

    @staticmethod
    def _a_decimal(valor) -> Decimal:
        """Convierte a Decimal exacto, validando y redondeando a centavos."""
        try:
            decimal = Decimal(str(valor))
        except InvalidOperation:
            raise ValueError(f"Monto inválido: {valor}") from None
        if not decimal.is_finite():
            raise ValueError(f"Monto inválido: {valor}")
        if abs(decimal) > MONTO_MAXIMO:
            raise ValueError("El monto es demasiado grande.")
        return decimal.quantize(CENTAVOS, rounding=ROUND_HALF_UP)

    def __str__(self) -> str:
        fecha_str = self.fecha.strftime("%Y-%m-%d %H:%M")
        return (
            f"[{fecha_str}] {self.tipo} | "
            f"Categoría: {self.categoria} | "
            f"Monto: ${self.monto:.2f}"
        )