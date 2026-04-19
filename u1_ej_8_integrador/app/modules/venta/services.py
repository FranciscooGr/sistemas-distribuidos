"""Capa de servicios (lógica de negocio) para el módulo de ventas."""

from typing import List, Optional

from .schemas import EstadoVenta, MetodoPago, VentaCreate, VentaRead, VentaUpdate

# ---------------------------------------------------------------------------
# Persistencia in-memory
# ---------------------------------------------------------------------------
db_ventas: List[VentaRead] = []
id_counter: int = 1


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _calcular_monto_final(monto_base: float, metodo_pago: MetodoPago) -> float:
    """Calcula el monto final según el método de pago.

    - EFECTIVO:       10 % de descuento.
    - TARJETA:         5 % de recargo.
    - TRANSFERENCIA:  sin modificaciones.
    """
    if metodo_pago == MetodoPago.EFECTIVO:
        return round(monto_base * 0.90, 2)
    if metodo_pago == MetodoPago.TARJETA:
        return round(monto_base * 1.05, 2)
    return round(monto_base, 2)


# ---------------------------------------------------------------------------
# CRUD + Reglas de negocio
# ---------------------------------------------------------------------------
def crear(data: VentaCreate) -> VentaRead:
    """Crea una venta, calcula monto_final y la persiste."""
    global id_counter

    monto_final = _calcular_monto_final(data.monto_base, data.metodo_pago)

    nueva = VentaRead(
        id=id_counter,
        monto_final=monto_final,
        **data.model_dump(),
    )

    db_ventas.append(nueva)
    id_counter += 1
    return nueva


def obtener_todas(
    skip: int = 0,
    limit: int = 10,
    *,
    monto_minimo: Optional[float] = None,
    metodo_pago: Optional[MetodoPago] = None,
) -> List[VentaRead]:
    """Retorna ventas paginadas con filtros opcionales."""
    resultado = db_ventas

    if monto_minimo is not None:
        resultado = [v for v in resultado if v.monto_base >= monto_minimo]

    if metodo_pago is not None:
        resultado = [v for v in resultado if v.metodo_pago == metodo_pago]

    return resultado[skip : skip + limit]


def obtener_por_id(id: int) -> Optional[VentaRead]:
    """Búsqueda lineal por ID. Retorna None si no existe."""
    for v in db_ventas:
        if v.id == id:
            return v
    return None


def actualizar(id: int, data: VentaUpdate) -> Optional[VentaRead]:
    """Reemplazo total de una venta existente. Recalcula monto_final."""
    monto_final = _calcular_monto_final(data.monto_base, data.metodo_pago)

    for index, v in enumerate(db_ventas):
        if v.id == id:
            actualizada = VentaRead(
                id=id,
                monto_final=monto_final,
                **data.model_dump(),
            )
            db_ventas[index] = actualizada
            return actualizada
    return None


def desactivar(id: int) -> Optional[VentaRead]:
    """Borrado lógico: cambia activo a False."""
    for index, v in enumerate(db_ventas):
        if v.id == id:
            v_dict = v.model_dump()
            v_dict["activo"] = False
            actualizada = VentaRead(**v_dict)
            db_ventas[index] = actualizada
            return actualizada
    return None


def pagar_venta(id: int) -> Optional[VentaRead]:
    """Cambia el estado a PAGADO.

    Retorna la venta actualizada, None si no existe.
    Lanza ValueError si el estado actual no es PENDIENTE.
    """
    for index, v in enumerate(db_ventas):
        if v.id == id:
            if v.estado != EstadoVenta.PENDIENTE:
                raise ValueError(
                    f"No se puede pagar: la venta tiene estado '{v.estado.value}'"
                )
            v_dict = v.model_dump()
            v_dict["estado"] = EstadoVenta.PAGADO
            actualizada = VentaRead(**v_dict)
            db_ventas[index] = actualizada
            return actualizada
    return None
