"""Endpoints HTTP para el módulo de ventas."""

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Path, Query, status

from . import schemas, services

router = APIRouter(prefix="/ventas", tags=["Ventas"])


# ── POST /ventas/     ─────Alta de una nueva venta calculando el total automáticamente ─────
@router.post(
    "/", response_model=schemas.VentaRead, status_code=status.HTTP_201_CREATED
)
def crear_venta(venta: schemas.VentaCreate):
    """Crea una nueva venta con monto_final calculado automáticamente."""
    return services.crear(venta)


# ── GET /ventas/ ────────────Listado general de ventas con soporte para paginación y filtros─────────────
@router.get(
    "/", response_model=List[schemas.VentaRead], status_code=status.HTTP_200_OK
)
def listar_ventas(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=50),
    monto_minimo: Optional[float] = Query(None, gt=0),
    metodo_pago: Optional[schemas.MetodoPago] = Query(None),
):
    """Retorna ventas paginadas con filtros opcionales."""
    return services.obtener_todas(
        skip, limit, monto_minimo=monto_minimo, metodo_pago=metodo_pago
    )


# ── GET /ventas/{id} ─────────Obtención del detalle de una venta específica por su ID───────────
@router.get(
    "/{id}", response_model=schemas.VentaRead, status_code=status.HTTP_200_OK
)
def detalle_venta(id: int = Path(..., gt=0)):
    """Retorna una venta por su ID."""
    venta = services.obtener_por_id(id)
    if not venta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venta no encontrada"
        )
    return venta


# ── PUT /ventas/{id} ─────────Reemplazo total de la venta y recálculo del monto final──────────────────
@router.put(
    "/{id}", response_model=schemas.VentaRead, status_code=status.HTTP_200_OK
)
def actualizar_venta(venta: schemas.VentaUpdate, id: int = Path(..., gt=0)):
    """Reemplazo total de una venta. Recalcula monto_final."""
    actualizada = services.actualizar(id, venta)
    if not actualizada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venta no encontrada"
        )
    return actualizada


# ── PUT /ventas/{id}/desactivar ──────────────Baja lógica sin borrar de la base de datos───────────
@router.put(
    "/{id}/desactivar",
    response_model=schemas.VentaRead,
    status_code=status.HTTP_200_OK,
)
def borrado_logico(id: int = Path(..., gt=0)):
    """Soft delete: desactiva la venta sin eliminarla de la lista."""
    desactivada = services.desactivar(id)
    if not desactivada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venta no encontrada"
        )
    return desactivada


# ── PATCH /ventas/{id}/pagar ────────────Transición de estado a PAGADO validando reglas──────────
@router.patch(
    "/{id}/pagar",
    response_model=schemas.VentaRead,
    status_code=status.HTTP_200_OK,
)
def pagar_venta(id: int = Path(..., gt=0)):
    """Cambia el estado de la venta a PAGADO (solo si está PENDIENTE)."""
    try:
        pagada = services.pagar_venta(id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        )

    if not pagada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venta no encontrada"
        )
    return pagada
