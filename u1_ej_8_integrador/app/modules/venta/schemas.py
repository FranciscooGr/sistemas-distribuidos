"""Schemas Pydantic para el módulo de ventas."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class MetodoPago(str, Enum):
    """Métodos de pago aceptados."""

    EFECTIVO = "EFECTIVO"
    TARJETA = "TARJETA"
    TRANSFERENCIA = "TRANSFERENCIA"


class EstadoVenta(str, Enum):
    """Estados posibles de una venta."""

    PENDIENTE = "PENDIENTE"
    PAGADO = "PAGADO"
    CANCELADO = "CANCELADO"


class VentaBase(BaseModel):
    """Campos compartidos por todos los esquemas de venta."""

    monto_base: float = Field(..., gt=0, description="Monto base de la venta (> 0)")
    metodo_pago: MetodoPago = Field(..., description="Método de pago utilizado")
    estado: EstadoVenta = Field(
        default=EstadoVenta.PENDIENTE, description="Estado actual de la venta"
    )
    notas: Optional[str] = Field(
        default=None, max_length=200, description="Notas opcionales (máx. 200 chars)"
    )
    activo: bool = Field(default=True, description="Indica si la venta está activa")


class VentaCreate(VentaBase):
    """Esquema para crear una venta. No incluye id ni monto_final."""

    pass


class VentaUpdate(VentaBase):
    """Esquema para reemplazo total de una venta. No incluye id ni monto_final."""

    pass


class VentaRead(VentaBase):
    """Esquema de lectura. Incluye id y monto_final calculado por el service."""

    id: int
    monto_final: float = Field(..., description="Monto final calculado según método de pago")
