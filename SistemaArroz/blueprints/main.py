from flask import Blueprint, render_template, request, g, session
from datetime import datetime, timedelta
import calendar
from . import login_required
from logic import (
    obtener_productos,
    obtener_almacenes_por_ingenio_logic,
    obtener_variedades_por_ingenio_logic,
    obtener_estadisticas_dashboard_logic,
    obtener_inventario_logic,
    obtener_historial_transacciones_logic
)

main_bp = Blueprint('main', __name__)

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Muestra el panel de estadísticas y finanzas."""
    hoy = datetime.now()
    periodo_tipo = request.args.get('periodo_tipo', 'ultimos_30_dias')
    
    # Valores para los filtros
    año_actual = hoy.year
    años_disponibles = list(range(año_actual, año_actual - 5, -1))
    meses_disponibles = [
        (1, 'Enero'), (2, 'Febrero'), (3, 'Marzo'), (4, 'Abril'), (5, 'Mayo'), (6, 'Junio'),
        (7, 'Julio'), (8, 'Agosto'), (9, 'Septiembre'), (10, 'Octubre'), (11, 'Noviembre'), (12, 'Diciembre')
    ]

    # Determinar el rango de fechas basado en los filtros
    if periodo_tipo == 'mensual':
        mes = int(request.args.get('mes', hoy.month))
        año = int(request.args.get('año', hoy.year))
        _, ultimo_dia = calendar.monthrange(año, mes)
        fecha_inicio = f"{año}-{mes:02d}-01"
        fecha_fin = f"{año}-{mes:02d}-{ultimo_dia}"
        titulo_periodo = f"{dict(meses_disponibles)[mes]} {año}"
    elif periodo_tipo == 'temporada':
        temporada = request.args.get('temporada', 'zafra')
        año = int(request.args.get('año', hoy.year))
        if temporada == 'zafra':
            fecha_inicio = f"{año}-02-01"
            fecha_fin = f"{año}-05-31"
            titulo_periodo = f"Zafra {año}"
        else: # Descanso
            fecha_inicio = f"{año}-06-01"
            fecha_fin = f"{año + 1}-01-31"
            titulo_periodo = f"Descanso {año}-{año+1}"
    else: # Default: ultimos_30_dias
        fecha_fin_dt = hoy
        fecha_inicio_dt = fecha_fin_dt - timedelta(days=29)
        fecha_inicio = fecha_inicio_dt.strftime('%Y-%m-%d')
        fecha_fin = fecha_fin_dt.strftime('%Y-%m-%d')
        titulo_periodo = "Últimos 30 días"

    stats = obtener_estadisticas_dashboard_logic(g.user['ingenio_id'], fecha_inicio, fecha_fin)
    
    return render_template('dashboard.html', stats=stats, 
                           titulo_periodo=titulo_periodo,
                           años=años_disponibles,
                           meses=meses_disponibles,
                           filtros_activos=request.args)

@main_bp.route('/compras')
@login_required
def compras():
    productos = obtener_productos()
    almacenes = obtener_almacenes_por_ingenio_logic(g.user['ingenio_id'])
    variedades = obtener_variedades_por_ingenio_logic(g.user['ingenio_id'])
    return render_template('index.html', productos=productos, almacenes=almacenes, variedades=variedades)

@main_bp.route('/carrito')
@login_required
def carrito():
    """Muestra el carrito de venta actual desde la sesión."""
    carrito = session.get('carrito', {})
    total = sum(item.get('cantidad', 0) * item.get('precio', 0) for item in carrito.values()) if isinstance(carrito, dict) else 0
    return render_template('carrito.html', carrito=carrito, total=total)

@main_bp.route('/inventario')
@login_required
def inventario():
    filtro_producto_id_str = request.args.get('producto_id', '').strip()
    filtro_lote = request.args.get('lote', '').strip()
    filtro_variedad = request.args.get('variedad', '').strip()
    filtro_fecha = request.args.get('fecha', '').strip()
    filtro_almacen_id_str = request.args.get('almacen_id', '').strip()

    filtro_producto_id = int(filtro_producto_id_str) if filtro_producto_id_str else None
    filtro_almacen_id = int(filtro_almacen_id_str) if filtro_almacen_id_str else None

    inventario_data = obtener_inventario_logic(
        ingenio_id=g.user['ingenio_id'],
        producto_id=filtro_producto_id,
        lote=filtro_lote,
        variedad=filtro_variedad,
        fecha=filtro_fecha,
        almacen_id=filtro_almacen_id
    )
    
    productos_para_filtro = obtener_productos()
    almacenes_para_filtro = obtener_almacenes_por_ingenio_logic(g.user['ingenio_id'])

    return render_template(
        'inventario.html', 
        inventario=inventario_data,
        productos=productos_para_filtro,
        almacenes=almacenes_para_filtro,
        filtros_activos=request.args
    )

@main_bp.route('/historial')
@login_required
def historial():
    hoy = datetime.now()
    periodo_tipo = request.args.get('periodo_tipo', 'todos')
    fecha_inicio, fecha_fin = None, None

    # Lógica de filtros de fecha
    # ... (código idéntico al de la función original)

    historial_data = obtener_historial_transacciones_logic(
        ingenio_id=g.user['ingenio_id'],
        tipo=request.args.get('tipo', '').strip() or None,
        producto_id=request.args.get('producto_id', type=int) or None,
        nombre=request.args.get('nombre', '').strip() or None,
        lote=request.args.get('lote', '').strip() or None,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin
    )
    
    productos_para_filtro = obtener_productos()
    años_disponibles = list(range(hoy.year, hoy.year - 5, -1))
    meses_disponibles = [(m, calendar.month_name[m]) for m in range(1, 13)]

    return render_template('historial.html', 
                           historial=historial_data, 
                           productos=productos_para_filtro,
                           filtros_activos=request.args,
                           años=años_disponibles,
                           meses=meses_disponibles)