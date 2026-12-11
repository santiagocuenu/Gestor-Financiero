from __future__ import annotations

import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from transaction import Transaccion
from repository import TransactionRepository

CERO = Decimal("0")


class FinanceService:
    """Lógica de negocio: calcula métricas y delega persistencia al repositorio."""

    def __init__(self, repository: TransactionRepository) -> None:
        self._repo = repository
        self._historial: list[Transaccion] = self._repo.cargar()
        self._total_ingresos: Decimal = CERO
        self._total_gastos: Decimal = CERO
        self._balance: Decimal = CERO
        self._recalcular()

    @property
    def historial(self) -> list[Transaccion]:
        return list(self._historial)

    @property
    def total_ingresos(self) -> Decimal:
        return self._total_ingresos

    @property
    def total_gastos(self) -> Decimal:
        return self._total_gastos

    @property
    def balance(self) -> Decimal:
        return self._balance

    def registrar_transaccion(self, transaccion: Transaccion) -> None:
        self._repo.agregar(transaccion)
        self._historial.append(transaccion)
        self._actualizar_incrementalmente(transaccion)

    def evaluar_estado(self) -> str:
        if self._balance < 0:
            return "Déficit"
        if self._balance > 0:
            return "Superávit"
        return "Neutral"

    def gastos_por_categoria(self) -> dict[str, Decimal]:
        totales: dict[str, Decimal] = defaultdict(Decimal)
        for t in self._historial:
            if t.tipo == "Gasto":
                totales[t.categoria] += t.monto
        return dict(sorted(totales.items(), key=lambda x: x[1], reverse=True))

    def ingresos_por_categoria(self) -> dict[str, Decimal]:
        totales: dict[str, Decimal] = defaultdict(Decimal)
        for t in self._historial:
            if t.tipo == "Ingreso":
                totales[t.categoria] += t.monto
        return dict(sorted(totales.items(), key=lambda x: x[1], reverse=True))

    def exportar_csv(self, ruta: Path) -> None:
        campos = ["fecha", "tipo", "categoria", "monto"]
        try:
            with open(ruta, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=campos)
                writer.writeheader()
                for t in self._historial:
                    writer.writerow({
                        "fecha": t.fecha.strftime("%Y-%m-%d %H:%M"),
                        "tipo": t.tipo,
                        "categoria": t.categoria,
                        "monto": f"{t.monto:.2f}",
                    })
        except OSError as e:
            raise RuntimeError(f"Error al exportar el historial: {e}") from e

    def _recalcular(self) -> None:
        self._total_ingresos = CERO
        self._total_gastos = CERO
        self._balance = CERO
        for t in self._historial:
            self._actualizar_incrementalmente(t)

    def _actualizar_incrementalmente(self, transaccion: Transaccion) -> None:
        if transaccion.tipo == "Ingreso":
            self._total_ingresos += transaccion.monto
        else:
            self._total_gastos += transaccion.monto
        self._balance = self._total_ingresos - self._total_gastos