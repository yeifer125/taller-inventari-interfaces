"""
Aplicación Flask - API REST para Gestión de Inventario
Taller de Repuestos Automotrices
"""

import os
import secrets
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from db import db
from collections import defaultdict
from functools import wraps
from sqlalchemy import or_
from dotenv import load_dotenv
from datetime import datetime
from werkzeug.exceptions import HTTPException
import json
from paths import base_dir, resource_dir, carpeta_datos, obtener_ip_local
from migraciones import migrar_ventas

# Cargar variables de entorno (junto al .exe si está empaquetado)
load_dotenv(os.path.join(base_dir(), '.env'))

# Inicializar aplicación
app = Flask(__name__)

# --- SERVIR DASHBOARD WEB ---
RUTA_DASHBOARD = os.path.join(resource_dir(), 'web_dashboard')

@app.route('/dashboard')
def servir_dashboard():
    return send_from_directory(RUTA_DASHBOARD, 'index.html')

@app.route('/dashboard/<path:filename>')
def servir_archivos_dashboard(filename):
    return send_from_directory(RUTA_DASHBOARD, filename)

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'sqlite:///' + os.path.join(carpeta_datos('instance'), 'taller_inventario.db')
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY') or secrets.token_hex(32)


# Inicializar extensiones
db.init_app(app)
socketio = SocketIO(app, cors_allowed_origins="*")
CORS(app)


from models import Producto, Factura, DetalleFactura, Empleado, Cliente, Premio, CanjePuntos, Configuracion

# Integración Facturación Electrónica Hacienda CR (opcional, no bloquea ventas)
try:
    from hacienda_integracion import emitir_factura_async, hacienda_disponible
    HACIENDA_HABILITADA = True
except Exception as _e:
    HACIENDA_HABILITADA = False
    print(f"[Hacienda] Módulo no disponible: {_e}")


def respuesta_error(mensaje, status_code=400):
    """Respuesta estándar para errores de validación/API."""
    return jsonify({'exito': False, 'error': mensaje}), status_code


def obtener_json_dict():
    """Obtiene y valida que el body sea un objeto JSON."""
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        raise ValueError('Se requiere un cuerpo JSON válido')
    return datos


# ============ RUTAS API - PRODUCTOS ============

@app.route('/api/productos', methods=['GET'])
def obtener_productos():
    """Obtener lista de todos los productos"""
    try:
        productos = Producto.query.filter_by(activo=True).all()
        return jsonify({
            'exito': True,
            'datos': [p.to_dict() for p in productos]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/productos/buscar', methods=['POST'])
def buscar_productos():
    """Buscar productos por código, nombre o pasillo - BÚSQUEDA SIMPLE"""
    try:
        datos = request.get_json(silent=True) or {}
        if not isinstance(datos, dict):
            return respuesta_error('Se requiere un cuerpo JSON válido', 400)

        termino = str(datos.get('termino', '')).strip().lower()
        
        query = Producto.query.filter_by(activo=True)
        
        if termino:
            query = query.filter(
                or_(
                    Producto.codigo_barra.ilike(f'%{termino}%'),
                    Producto.nombre.ilike(f'%{termino}%'),
                    Producto.pasillo.ilike(f'%{termino}%')
                )
            )
        
        productos = query.all()
        return jsonify({
            'exito': True,
            'total': len(productos),
            'datos': [p.to_dict() for p in productos]
        }), 200
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/productos/buscar-avanzada', methods=['POST'])
def buscar_productos_avanzada():
    """BÚSQUEDA INTELIGENTE con filtros: marca, modelo, año, categoría"""
    try:
        datos = request.get_json(silent=True) or {}
        if not isinstance(datos, dict):
            return respuesta_error('Se requiere un cuerpo JSON válido', 400)

        # Parámetros de búsqueda
        termino = str(datos.get('termino', '')).strip().lower()
        marca = str(datos.get('marca', '')).strip().lower()
        modelo = str(datos.get('modelo', '')).strip().lower()
        categoria = str(datos.get('categoria', '')).strip().lower()
        año = datos.get('año')  # Año exacto para filtrar
        
        query = Producto.query.filter_by(activo=True)
        
        # Búsqueda por término (nombre, descripción, código)
        if termino:
            query = query.filter(
                or_(
                    Producto.codigo_barra.ilike(f'%{termino}%'),
                    Producto.nombre.ilike(f'%{termino}%'),
                    Producto.descripcion.ilike(f'%{termino}%'),
                    Producto.codigo_oem.ilike(f'%{termino}%')
                )
            )
        
        # Filtro por marca (ej: Toyota, Nissan)
        if marca:
            query = query.filter(Producto.marca_vehiculo.ilike(f'%{marca}%'))
        
        # Filtro por modelo (ej: Corolla, D21)
        if modelo:
            query = query.filter(Producto.modelo_vehiculo.ilike(f'%{modelo}%'))
        
        # Filtro por categoría (ej: Filtro de aire)
        if categoria:
            query = query.filter(Producto.categoria.ilike(f'%{categoria}%'))
        
        # Filtro por año exacto o rango
        if año:
            try:
                año_int = int(año)
                query = query.filter(
                    (Producto.año_inicio <= año_int) & 
                    ((Producto.año_fin >= año_int) | (Producto.año_fin.is_(None)))
                )
            except ValueError:
                pass
        
        productos = query.all()
        
        return jsonify({
            'exito': True,
            'total': len(productos),
            'filtros_aplicados': {
                'termino': termino if termino else None,
                'marca': marca if marca else None,
                'modelo': modelo if modelo else None,
                'categoria': categoria if categoria else None,
                'año': año if año else None
            },
            'datos': [p.to_dict() for p in productos]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/productos/<int:id>', methods=['GET'])
def obtener_producto(id):
    """Obtener producto por ID"""
    producto = db.session.get(Producto, id)
    if not producto:
        return respuesta_error('Producto no encontrado', 404)
    return jsonify({'exito': True, 'datos': producto.to_dict()}), 200


@app.route('/api/productos', methods=['POST'])
def crear_producto():
    """Crear nuevo producto"""
    try:
        datos = obtener_json_dict()

        codigo_barra = str(datos.get('codigo_barra', '')).strip()
        nombre = str(datos.get('nombre', '')).strip()
        if not codigo_barra:
            return respuesta_error('El código de barra es requerido', 400)
        if not nombre:
            return respuesta_error('El nombre es requerido', 400)

        try:
            precio = float(datos.get('precio'))
        except (TypeError, ValueError):
            return respuesta_error('El precio debe ser numérico', 400)

        if precio < 0:
            return respuesta_error('El precio no puede ser negativo', 400)

        try:
            cantidad = int(datos.get('cantidad', 0))
        except (TypeError, ValueError):
            return respuesta_error('La cantidad debe ser un número entero', 400)
        if cantidad < 0:
            return respuesta_error('La cantidad no puede ser negativa', 400)
        
        # Validar que no exista producto con mismo código de barra
        if Producto.query.filter_by(codigo_barra=codigo_barra).first():
            return jsonify({'exito': False, 'error': 'Código de barra ya existe'}), 400
        
        producto = Producto(
            codigo_barra=codigo_barra,
            nombre=nombre,
            descripcion=datos.get('descripcion'),
            precio=precio,
            cantidad=cantidad,
            pasillo=datos.get('pasillo'),
            estante=datos.get('estante'),
            proveedor=datos.get('proveedor'),
            # Ficha técnica del PRODUCTO (marca del repuesto)
            marca=datos.get('marca'),  # "Castrol", "Bosch", "NGK"
            modelo=datos.get('modelo'),  # "BA4800", "20W50"
            año=datos.get('año'),  # Año del repuesto
            # Compatibilidad con VEHÍCULO
            categoria=datos.get('categoria'),  # "Filtro de aire", "Filtro de gasolina"
            marca_vehiculo=datos.get('marca_vehiculo'),  # "Toyota", "Nissan"
            modelo_vehiculo=datos.get('modelo_vehiculo'),  # "Corolla", "D21"
            año_inicio=datos.get('año_inicio'),  # 1980
            año_fin=datos.get('año_fin'),  # 2000
            codigo_oem=datos.get('codigo_oem')  # Código del fabricante
        )
        
        db.session.add(producto)
        db.session.commit()
        
        # Notificar a clientes conectados
        socketio.emit('producto_creado', producto.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Producto creado',
            'datos': producto.to_dict()
        }), 201
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/productos/<int:id>', methods=['PUT'])
def actualizar_producto(id):
    """Actualizar producto"""
    try:
        producto = db.session.get(Producto, id)
        if not producto:
            return respuesta_error('Producto no encontrado', 404)

        datos = obtener_json_dict()
        if not datos:
            return respuesta_error('No se recibieron campos para actualizar', 400)

        campos_permitidos = {
            'codigo_barra', 'nombre', 'descripcion', 'precio', 'cantidad',
            'pasillo', 'estante', 'proveedor', 'activo',
            # Ficha técnica del PRODUCTO (marca del repuesto: Castrol, Bosch, NGK...)
            'marca', 'modelo', 'año',
            # Compatibilidad con VEHÍCULO (Toyota, Corolla, rango de años)
            'categoria', 'marca_vehiculo', 'modelo_vehiculo', 
            'año_inicio', 'año_fin', 'codigo_oem'
        }
        campos_invalidos = sorted(set(datos.keys()) - campos_permitidos)
        if campos_invalidos:
            return respuesta_error(
                f"Campos no permitidos: {', '.join(campos_invalidos)}",
                400
            )
        
        # Validar código de barra único
        if 'codigo_barra' in datos:
            nuevo_codigo = str(datos['codigo_barra']).strip()
            if not nuevo_codigo:
                return respuesta_error('El código de barra no puede estar vacío', 400)
            existente = Producto.query.filter_by(codigo_barra=datos['codigo_barra']).first()
            if existente and existente.id != id:
                return jsonify({'exito': False, 'error': 'Código de barra ya existe'}), 400
            datos['codigo_barra'] = nuevo_codigo

        if 'nombre' in datos:
            nuevo_nombre = str(datos['nombre']).strip()
            if not nuevo_nombre:
                return respuesta_error('El nombre no puede estar vacío', 400)
            datos['nombre'] = nuevo_nombre

        if 'precio' in datos:
            try:
                datos['precio'] = float(datos['precio'])
            except (TypeError, ValueError):
                return respuesta_error('El precio debe ser numérico', 400)
            if datos['precio'] < 0:
                return respuesta_error('El precio no puede ser negativo', 400)
        
        if 'cantidad' in datos:
            try:
                datos['cantidad'] = int(datos['cantidad'])
            except (TypeError, ValueError):
                return respuesta_error('La cantidad debe ser un número entero', 400)
            if datos['cantidad'] < 0:
                return respuesta_error('La cantidad no puede ser negativa', 400)

        if 'activo' in datos and not isinstance(datos['activo'], bool):
            return respuesta_error('El campo activo debe ser booleano', 400)
        
        for campo, valor in datos.items():
            setattr(producto, campo, valor)
        
        db.session.commit()
        
        # Notificar cambios
        socketio.emit('producto_actualizado', producto.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Producto actualizado',
            'datos': producto.to_dict()
        }), 200
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/productos/<int:id>', methods=['DELETE'])
def eliminar_producto(id):
    """Eliminar producto (marcar como inactivo)"""
    try:
        producto = Producto.query.get_or_404(id)
        producto.activo = False
        db.session.commit()
        
        # Notificar eliminación
        socketio.emit('producto_eliminado', {'id': id})
        
        return jsonify({'exito': True, 'mensaje': 'Producto eliminado'}), 200
    except HTTPException:
        raise
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


# ============ RUTAS API - EMPLEADOS ============

@app.route('/api/empleados', methods=['GET'])
def obtener_empleados():
    """Obtener lista de todos los empleados activos"""
    try:
        empleados = Empleado.query.filter_by(activo=True).all()
        return jsonify({
            'exito': True,
            'datos': [e.to_dict() for e in empleados]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/empleados/<int:id>', methods=['GET'])
def obtener_empleado(id):
    """Obtener empleado por ID"""
    empleado = db.session.get(Empleado, id)
    if not empleado or not empleado.activo:
        return respuesta_error('Empleado no encontrado', 404)
    return jsonify({'exito': True, 'datos': empleado.to_dict()}), 200


@app.route('/api/empleados', methods=['POST'])
def crear_empleado():
    """Crear nuevo empleado"""
    try:
        datos = obtener_json_dict()

        nombre = str(datos.get('nombre', '')).strip()
        apellido = str(datos.get('apellido', '')).strip()
        cedula = str(datos.get('cedula', '')).strip()
        
        if not nombre:
            return respuesta_error('El nombre es requerido', 400)
        if not apellido:
            return respuesta_error('El apellido es requerido', 400)
        if not cedula:
            return respuesta_error('La cédula es requerida', 400)

        # Validar que no exista empleado con misma cédula
        if Empleado.query.filter_by(cedula=cedula).first():
            return jsonify({'exito': False, 'error': 'Cédula ya existe'}), 400
        
        # Validar salario si se proporciona
        salario = datos.get('salario')
        if salario is not None:
            try:
                salario = float(salario)
                if salario < 0:
                    return respuesta_error('El salario no puede ser negativo', 400)
            except (TypeError, ValueError):
                return respuesta_error('El salario debe ser numérico', 400)
        
        empleado = Empleado(
            nombre=nombre,
            apellido=apellido,
            cedula=cedula,
            telefono=datos.get('telefono'),
            email=datos.get('email'),
            especialidad=datos.get('especialidad'),
            cargo=datos.get('cargo'),
            salario=salario,
            puntos_acumulados=0
        )
        
        db.session.add(empleado)
        db.session.commit()
        
        # Notificar a clientes conectados
        socketio.emit('empleado_creado', empleado.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Empleado creado',
            'datos': empleado.to_dict()
        }), 201
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/empleados/<int:id>', methods=['PUT'])
def actualizar_empleado(id):
    """Actualizar empleado"""
    try:
        empleado = db.session.get(Empleado, id)
        if not empleado:
            return respuesta_error('Empleado no encontrado', 404)

        datos = obtener_json_dict()
        if not datos:
            return respuesta_error('No se recibieron campos para actualizar', 400)

        campos_permitidos = {
            'nombre', 'apellido', 'cedula', 'telefono', 'email',
            'especialidad', 'cargo', 'salario', 'activo', 'puntos_acumulados'
        }
        campos_invalidos = sorted(set(datos.keys()) - campos_permitidos)
        if campos_invalidos:
            return respuesta_error(
                f"Campos no permitidos: {', '.join(campos_invalidos)}",
                400
            )
        
        # Validar cédula única
        if 'cedula' in datos:
            nueva_cedula = str(datos['cedula']).strip()
            if not nueva_cedula:
                return respuesta_error('La cédula no puede estar vacía', 400)
            existente = Empleado.query.filter_by(cedula=nueva_cedula).first()
            if existente and existente.id != id:
                return jsonify({'exito': False, 'error': 'Cédula ya existe'}), 400
            datos['cedula'] = nueva_cedula

        # Validar nombre y apellido
        if 'nombre' in datos:
            nuevo_nombre = str(datos['nombre']).strip()
            if not nuevo_nombre:
                return respuesta_error('El nombre no puede estar vacío', 400)
            datos['nombre'] = nuevo_nombre

        if 'apellido' in datos:
            nuevo_apellido = str(datos['apellido']).strip()
            if not nuevo_apellido:
                return respuesta_error('El apellido no puede estar vacío', 400)
            datos['apellido'] = nuevo_apellido

        # Validar salario
        if 'salario' in datos:
            try:
                datos['salario'] = float(datos['salario'])
                if datos['salario'] < 0:
                    return respuesta_error('El salario no puede ser negativo', 400)
            except (TypeError, ValueError):
                return respuesta_error('El salario debe ser numérico', 400)

        if 'activo' in datos and not isinstance(datos['activo'], bool):
            return respuesta_error('El campo activo debe ser booleano', 400)
        
        for campo, valor in datos.items():
            setattr(empleado, campo, valor)
        
        db.session.commit()
        
        # Notificar cambios
        socketio.emit('empleado_actualizado', empleado.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Empleado actualizado',
            'datos': empleado.to_dict()
        }), 200
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/empleados/<int:id>', methods=['DELETE'])
def eliminar_empleado(id):
    """Eliminar empleado (marcar como inactivo)"""
    try:
        empleado = Empleado.query.get_or_404(id)
        empleado.activo = False
        db.session.commit()
        
        # Notificar eliminación
        socketio.emit('empleado_eliminado', {'id': id})
        
        return jsonify({'exito': True, 'mensaje': 'Empleado eliminado'}), 200
    except HTTPException:
        raise
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/empleados/mecanicos', methods=['GET'])
def obtener_mecanicos():
    """Obtener lista de mecanicos activos para asignar a trabajos"""
    try:
        mecanicos = Empleado.query.filter_by(
            activo=True
        ).filter(
            Empleado.cargo.ilike('%mecanico%') |
            Empleado.especialidad.ilike('%mecanica%')
        ).all()
        
        return jsonify({
            'exito': True,
            'datos': [e.to_dict() for e in mecanicos]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


# ============ RUTAS API - CLIENTES Y PUNTOS ============

@app.route('/api/clientes', methods=['GET'])
def obtener_clientes():
    """Obtener lista de todos los clientes activos"""
    try:
        clientes = Cliente.query.filter_by(activo=True).all()
        return jsonify({
            'exito': True,
            'datos': [c.to_dict() for c in clientes]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/clientes/<int:id>', methods=['GET'])
def obtener_cliente(id):
    """Obtener cliente por ID"""
    cliente = db.session.get(Cliente, id)
    if not cliente or not cliente.activo:
        return respuesta_error('Cliente no encontrado', 404)
    return jsonify({'exito': True, 'datos': cliente.to_dict()}), 200


@app.route('/api/clientes', methods=['POST'])
def crear_cliente():
    """Crear nuevo cliente"""
    try:
        datos = obtener_json_dict()

        nombre = str(datos.get('nombre', '')).strip()
        cedula = str(datos.get('cedula', '')).strip()
        
        if not nombre:
            return respuesta_error('El nombre es requerido', 400)
        if not cedula:
            return respuesta_error('La cédula es requerida', 400)

        # Validar que no exista cliente con misma cédula
        if Cliente.query.filter_by(cedula=cedula).first():
            return jsonify({'exito': False, 'error': 'Cédula ya existe'}), 400
        
        cliente = Cliente(
            nombre=nombre,
            cedula=cedula,
            telefono=datos.get('telefono'),
            email=datos.get('email'),
            direccion=datos.get('direccion')
        )
        
        db.session.add(cliente)
        db.session.commit()
        
        # Notificar a clientes conectados
        socketio.emit('cliente_creado', cliente.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Cliente creado',
            'datos': cliente.to_dict()
        }), 201
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/clientes/<int:id>', methods=['PUT'])
def actualizar_cliente(id):
    """Actualizar cliente"""
    try:
        cliente = db.session.get(Cliente, id)
        if not cliente:
            return respuesta_error('Cliente no encontrado', 404)

        datos = obtener_json_dict()
        if not datos:
            return respuesta_error('No se recibieron campos para actualizar', 400)

        campos_permitidos = {
            'nombre', 'cedula', 'telefono', 'email', 'direccion', 'activo'
        }
        campos_invalidos = sorted(set(datos.keys()) - campos_permitidos)
        if campos_invalidos:
            return respuesta_error(
                f"Campos no permitidos: {', '.join(campos_invalidos)}",
                400
            )
        
        # Validar cédula única
        if 'cedula' in datos:
            nueva_cedula = str(datos['cedula']).strip()
            if not nueva_cedula:
                return respuesta_error('La cédula no puede estar vacía', 400)
            existente = Cliente.query.filter_by(cedula=nueva_cedula).first()
            if existente and existente.id != id:
                return jsonify({'exito': False, 'error': 'Cédula ya existe'}), 400
            datos['cedula'] = nueva_cedula

        # Validar nombre
        if 'nombre' in datos:
            nuevo_nombre = str(datos['nombre']).strip()
            if not nuevo_nombre:
                return respuesta_error('El nombre no puede estar vacío', 400)
            datos['nombre'] = nuevo_nombre

        if 'activo' in datos and not isinstance(datos['activo'], bool):
            return respuesta_error('El campo activo debe ser booleano', 400)
        
        for campo, valor in datos.items():
            setattr(cliente, campo, valor)
        
        db.session.commit()
        
        # Notificar cambios
        socketio.emit('cliente_actualizado', cliente.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Cliente actualizado',
            'datos': cliente.to_dict()
        }), 200
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/clientes/buscar', methods=['POST'])
def buscar_clientes():
    """Buscar clientes por nombre, cédula o teléfono"""
    try:
        datos = request.get_json(silent=True) or {}
        if not isinstance(datos, dict):
            return respuesta_error('Se requiere un cuerpo JSON válido', 400)

        termino = str(datos.get('termino', '')).strip().lower()
        
        query = Cliente.query.filter_by(activo=True)
        
        if termino:
            query = query.filter(
                or_(
                    Cliente.nombre.ilike(f'%{termino}%'),
                    Cliente.cedula.ilike(f'%{termino}%'),
                    Cliente.telefono.ilike(f'%{termino}%')
                )
            )
        
        clientes = query.all()
        return jsonify({
            'exito': True,
            'total': len(clientes),
            'datos': [c.to_dict() for c in clientes]
        }), 200
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


# ============ RUTAS API - PREMIOS ============

@app.route('/api/premios', methods=['GET'])
def obtener_premios():
    """Obtener lista de todos los premios activos"""
    try:
        solo_destacados = request.args.get('destacados', 'false').lower() == 'true'
        
        query = Premio.query.filter_by(activo=True)
        if solo_destacados:
            query = query.filter_by(destacado=True)
            
        premios = query.order_by(Premio.nombre).all()
        return jsonify({
            'exito': True,
            'datos': [p.to_dict() for p in premios]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/premios/<int:id>', methods=['GET'])
def obtener_premio(id):
    """Obtener premio por ID"""
    premio = db.session.get(Premio, id)
    if not premio or not premio.activo:
        return respuesta_error('Premio no encontrado', 404)
    return jsonify({'exito': True, 'datos': premio.to_dict()}), 200


@app.route('/api/premios', methods=['POST'])
def crear_premio():
    """Crear nuevo premio"""
    try:
        datos = obtener_json_dict()

        nombre = str(datos.get('nombre', '')).strip()
        puntos_requeridos = datos.get('puntos_requeridos')
        
        if not nombre:
            return respuesta_error('El nombre es requerido', 400)
        if puntos_requeridos is None or puntos_requeridos <= 0:
            return respuesta_error('Los puntos requeridos deben ser mayores a 0', 400)

        premio = Premio(
            nombre=nombre,
            descripcion=datos.get('descripcion'),
            puntos_requeridos=int(puntos_requeridos),
            valor_estimado=datos.get('valor_estimado'),
            categoria=datos.get('categoria'),
            stock_disponible=datos.get('stock_disponible', 0),
            imagen=datos.get('imagen'),
            destacado=datos.get('destacado', False)
        )
        
        db.session.add(premio)
        db.session.commit()
        
        # Notificar a clientes conectados
        socketio.emit('premio_creado', premio.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Premio creado',
            'datos': premio.to_dict()
        }), 201
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/premios/<int:id>', methods=['PUT'])
def actualizar_premio(id):
    """Actualizar premio"""
    try:
        premio = db.session.get(Premio, id)
        if not premio:
            return respuesta_error('Premio no encontrado', 404)

        datos = obtener_json_dict()
        if not datos:
            return respuesta_error('No se recibieron campos para actualizar', 400)

        campos_permitidos = {
            'nombre', 'descripcion', 'puntos_requeridos', 'valor_estimado',
            'categoria', 'stock_disponible', 'imagen', 'activo', 'destacado'
        }
        campos_invalidos = sorted(set(datos.keys()) - campos_permitidos)
        if campos_invalidos:
            return respuesta_error(
                f"Campos no permitidos: {', '.join(campos_invalidos)}",
                400
            )
        
        # Validar puntos requeridos
        if 'puntos_requeridos' in datos:
            puntos = datos['puntos_requeridos']
            try:
                puntos = int(puntos)
                if puntos <= 0:
                    return respuesta_error('Los puntos requeridos deben ser mayores a 0', 400)
                datos['puntos_requeridos'] = puntos
            except (TypeError, ValueError):
                return respuesta_error('Los puntos requeridos deben ser un número entero', 400)

        # Validar stock
        if 'stock_disponible' in datos:
            try:
                datos['stock_disponible'] = int(datos['stock_disponible'])
                if datos['stock_disponible'] < 0:
                    return respuesta_error('El stock no puede ser negativo', 400)
            except (TypeError, ValueError):
                return respuesta_error('El stock debe ser un número entero', 400)

        if 'activo' in datos and not isinstance(datos['activo'], bool):
            return respuesta_error('El campo activo debe ser booleano', 400)
        
        if 'destacado' in datos and not isinstance(datos['destacado'], bool):
            return respuesta_error('El campo destacado debe ser booleano', 400)
        
        for campo, valor in datos.items():
            setattr(premio, campo, valor)
        
        db.session.commit()
        
        # Notificar cambios
        socketio.emit('premio_actualizado', premio.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Premio actualizado',
            'datos': premio.to_dict()
        }), 200
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


# ============ RUTAS API - CANJES ============

@app.route('/api/canjes', methods=['POST'])
def realizar_canje():
    """Realizar canje de puntos por premio"""
    try:
        datos = obtener_json_dict()
        
        cliente_id = datos.get('cliente_id')
        premio_id = datos.get('premio_id')
        
        if not cliente_id or not premio_id:
            return respuesta_error('Cliente y premio son requeridos', 400)
        
        # Validar cliente
        cliente = db.session.get(Cliente, cliente_id)
        if not cliente or not cliente.activo:
            return respuesta_error('Cliente no encontrado o inactivo', 404)
        
        # Validar premio
        premio = db.session.get(Premio, premio_id)
        if not premio or not premio.activo:
            return respuesta_error('Premio no encontrado o inactivo', 404)
        
        # Validar puntos disponibles
        if cliente.puntos_acumulados < premio.puntos_requeridos:
            return respuesta_error('Puntos insuficientes para este canje', 400)
        
        # Validar stock
        if premio.stock_disponible <= 0:
            return respuesta_error('Premio sin stock disponible', 400)
        
        # Realizar canje
        canje = CanjePuntos(
            cliente_id=cliente_id,
            premio_id=premio_id,
            puntos_utilizados=premio.puntos_requeridos,
            estado='entregado',
            fecha_entrega=datetime.utcnow(),
            notas=datos.get('notas')
        )
        
        # Actualizar puntos del cliente
        cliente.puntos_acumulados -= premio.puntos_requeridos
        cliente.puntos_canjeados += premio.puntos_requeridos
        
        # Actualizar stock del premio
        premio.stock_disponible -= 1
        
        db.session.add(canje)
        db.session.commit()
        
        # Notificar
        socketio.emit('canje_realizado', canje.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Canje realizado exitosamente',
            'datos': canje.to_dict()
        }), 201
        
    except ValueError as e:
        return respuesta_error(str(e), 400)
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/canjes/cliente/<int:cliente_id>', methods=['GET'])
def obtener_canjes_cliente(cliente_id):
    """Obtener historial de canjes de un cliente"""
    try:
        cliente = db.session.get(Cliente, cliente_id)
        if not cliente:
            return respuesta_error('Cliente no encontrado', 404)
        
        canjes = CanjePuntos.query.filter_by(cliente_id=cliente_id).order_by(CanjePuntos.fecha_canje.desc()).all()
        
        return jsonify({
            'exito': True,
            'cliente': cliente.to_dict(),
            'total_canjes': len(canjes),
            'datos': [c.to_dict() for c in canjes]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/canjes', methods=['GET'])
def obtener_canjes():
    """Obtener todos los canjes (para administradores)"""
    try:
        limite = request.args.get('limite', 50, type=int)
        canjes = CanjePuntos.query.order_by(CanjePuntos.fecha_canje.desc()).limit(limite).all()
        
        return jsonify({
            'exito': True,
            'datos': [c.to_dict() for c in canjes]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


# ============ RUTAS API - FACTURAS ============

@app.route('/api/facturas', methods=['GET'])
def obtener_facturas():
    """Obtener lista de facturas"""
    try:
        facturas = Factura.query.order_by(Factura.fecha.desc()).all()
        return jsonify({
            'exito': True,
            'datos': [f.to_dict() for f in facturas]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/facturas/nueva', methods=['POST'])
def crear_factura():
    """Crear nueva factura o trabajo de taller"""
    try:
        datos = obtener_json_dict()
        detalles_entrada = datos.get('detalles')
        if not detalles_entrada:
            return respuesta_error('La factura debe incluir al menos un detalle', 400)
        if not isinstance(detalles_entrada, list):
            return respuesta_error('El campo "detalles" debe ser una lista', 400)

        tipo = datos.get('tipo', 'venta')
        estado = datos.get('estado', 'completada')
        empleado_id = datos.get('empleado_id')  # Para trabajos de taller
        cliente_id = datos.get('cliente_id')  # Para sistema de puntos

        # IVA configurable: la app puede enviar 'iva_porcentaje' (ej: 13, 4, 0).
        # Si no lo envía, se usa 13% (IVA general de Costa Rica).
        try:
            iva_porcentaje = float(datos.get('iva_porcentaje', 13))
        except (TypeError, ValueError):
            return respuesta_error('iva_porcentaje debe ser un número', 400)
        if iva_porcentaje < 0 or iva_porcentaje > 100:
            return respuesta_error('iva_porcentaje debe estar entre 0 y 100', 400)
        
        # Validar empleado si se proporciona
        empleado = None
        if empleado_id:
            empleado = db.session.get(Empleado, empleado_id)
            if not empleado or not empleado.activo:
                return respuesta_error('Empleado no válido o inactivo', 400)
        
        # Validar cliente si se proporciona
        cliente = None
        if cliente_id:
            cliente = db.session.get(Cliente, cliente_id)
            if not cliente or not cliente.activo:
                return respuesta_error('Cliente no válido o inactivo', 400)
        
        ultima = Factura.query.order_by(Factura.id.desc()).first()
        prefijo = "TRB" if tipo == 'trabajo' else "FAC"
        numero = f"{prefijo}-{(ultima.id + 1) if ultima else 1:06d}"
        
        try:
            costo_mecanica = float(datos.get('costo_mecanica', 0))
        except (TypeError, ValueError):
            return respuesta_error('costo_mecanica debe ser un número', 400)
        if costo_mecanica < 0:
            return respuesta_error('costo_mecanica no puede ser negativo', 400)

        metodos_pago = {'efectivo', 'tarjeta', 'sinpe', 'transferencia'}
        metodo_pago = str(datos.get('metodo_pago', 'efectivo')).strip().lower()
        if metodo_pago not in metodos_pago:
            return respuesta_error(
                'Método de pago no válido. Use efectivo, tarjeta, sinpe o transferencia', 400
            )

        try:
            descuento_general = float(datos.get('descuento', 0) or 0)
        except (TypeError, ValueError):
            return respuesta_error('descuento debe ser un número', 400)
        if descuento_general < 0:
            return respuesta_error('descuento no puede ser negativo', 400)

        factura = Factura(
            numero_factura=numero,
            cliente=datos.get('cliente', 'Consumidor Final'),  # Campo legacy
            cliente_id=cliente_id,  # Nuevo campo para puntos
            metodo_pago=metodo_pago,
            placa=datos.get('placa'),
            costo_mecanica=costo_mecanica,
            tipo=tipo,
            estado=estado,
            empleado_id=empleado_id,
            total=0,
            impuesto=0
        )

        # Datos del receptor para Facturación Electrónica Hacienda (opcionales)
        receptor = datos.get('receptor') or {}
        factura.receptor_tipo_id = receptor.get('tipo_identificacion')
        factura.receptor_num_id = receptor.get('numero_identificacion')
        factura.receptor_correo = receptor.get('correo')
        factura.estado_hacienda = 'no_enviado'
        
        db.session.add(factura)
        db.session.flush()

        total_repuestos = 0
        
        for d in detalles_entrada:
            if not isinstance(d, dict):
                return respuesta_error('Cada detalle debe ser un objeto con producto_id y cantidad', 400)

            producto_id = d.get('producto_id')
            cantidad = d.get('cantidad')
            if producto_id is None or cantidad is None:
                return respuesta_error('Cada detalle requiere "producto_id" y "cantidad"', 400)

            try:
                cantidad = int(cantidad)
            except (TypeError, ValueError):
                return respuesta_error('La cantidad debe ser un número entero', 400)
            if cantidad <= 0:
                return respuesta_error('La cantidad debe ser mayor que 0', 400)

            producto = db.session.get(Producto, producto_id)
            if not producto:
                return respuesta_error(f'Producto ID {producto_id} no encontrado', 400)

            if producto.cantidad < cantidad:
                return respuesta_error(f'Stock insuficiente de {producto.nombre}', 400)

            precio = d.get('precio_unitario', producto.precio)
            try:
                precio = float(precio)
            except (TypeError, ValueError):
                return respuesta_error('El precio_unitario debe ser un número', 400)
            if precio < 0:
                return respuesta_error('El precio_unitario no puede ser negativo', 400)

            subtotal_bruto = cantidad * precio
            try:
                descuento_linea = float(d.get('descuento', 0) or 0)
            except (TypeError, ValueError):
                return respuesta_error('El descuento de línea debe ser numérico', 400)
            if descuento_linea < 0 or descuento_linea > subtotal_bruto:
                return respuesta_error('El descuento de línea no puede superar el subtotal', 400)
            subtotal = subtotal_bruto - descuento_linea

            detalle_obj = DetalleFactura(
                factura_id=factura.id,
                producto_id=producto.id,
                cantidad=cantidad,
                precio_unitario=precio,
                descuento=descuento_linea,
                subtotal=subtotal
            )
            db.session.add(detalle_obj)

            # REBAJAR STOCK SIEMPRE
            producto.cantidad -= cantidad
            total_repuestos += subtotal
        
        subtotal_general = total_repuestos + costo_mecanica
        if descuento_general > subtotal_general:
            return respuesta_error('El descuento general no puede superar el subtotal', 400)
        subtotal_neto = subtotal_general - descuento_general
        factura.subtotal = subtotal_general
        factura.descuento = descuento_general
        factura.impuesto = subtotal_neto * (iva_porcentaje / 100)
        factura.total = subtotal_neto + factura.impuesto

        try:
            efectivo_recibido = float(datos.get('efectivo_recibido', 0) or 0)
        except (TypeError, ValueError):
            return respuesta_error('efectivo_recibido debe ser un número', 400)
        if efectivo_recibido < 0:
            return respuesta_error('efectivo_recibido no puede ser negativo', 400)
        if metodo_pago == 'efectivo' and efectivo_recibido < factura.total:
            return respuesta_error('El efectivo recibido es menor que el total', 400)
        factura.efectivo_recibido = efectivo_recibido
        factura.cambio = max(0, efectivo_recibido - factura.total) if metodo_pago == 'efectivo' else 0
        
        # Calcular y asignar puntos (1 punto por cada 10,000 colones)
        puntos_ganados = int(factura.total // 10000)

        if estado == 'completada':
            # Puntos para el cliente
            if cliente:
                factura.puntos_ganados = puntos_ganados
                cliente.puntos_acumulados += puntos_ganados
                cliente.total_compras += factura.total
                cliente.fecha_ultima_compra = factura.fecha

            # Puntos para el empleado (Mecanico)
            if empleado:
                factura.puntos_ganados_empleado = puntos_ganados
                empleado.puntos_acumulados += puntos_ganados
        else:
            factura.puntos_ganados = 0
            factura.puntos_ganados_empleado = 0

        db.session.commit()
        socketio.emit('factura_creada', factura.to_dict())

        # Emitir a Hacienda en segundo plano (solo ventas/facturas completadas)
        # Respeta: toggle global + override por factura (datos['enviar_hacienda'])
        hacienda_global = Configuracion.obtener_bool('hacienda_activo', default=True)
        enviar_hacienda = datos.get('enviar_hacienda', True)  # override por factura
        if HACIENDA_HABILITADA and estado == 'completada' and tipo == 'venta' \
                and hacienda_global and enviar_hacienda:
            try:
                if hacienda_disponible():
                    emitir_factura_async(app, socketio, factura.id)
                else:
                    factura.estado_hacienda = 'no_configurado'
                    db.session.commit()
            except Exception as _he:
                print(f"[Hacienda] No se pudo iniciar emisión: {_he}")
        elif not enviar_hacienda or not hacienda_global:
            # Marcado explícitamente para NO enviar a Hacienda
            factura.estado_hacienda = 'omitido'
            db.session.commit()
        
        mensaje_respuesta = 'Orden/Factura guardada correctamente'
        if puntos_ganados > 0:
            if cliente:
                mensaje_respuesta += f'. Cliente ganó {puntos_ganados} puntos'
            if empleado:
                mensaje_respuesta += f'. Empleado {empleado.nombre} ganó {puntos_ganados} puntos'
        
        return jsonify({
            'exito': True,
            'mensaje': mensaje_respuesta,
            'datos': factura.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/facturas/<int:id>', methods=['GET'])
def obtener_factura(id):
    """Obtener detalle de factura con NOMBRES DE PRODUCTOS"""
    factura = db.session.get(Factura, id)
    if not factura:
        return respuesta_error('Factura no encontrada', 404)
    
    datos = factura.to_dict()
    detalles_con_nombre = []
    # USAMOS detalles_factura QUE ES EL NOMBRE CORRECTO EN EL MODELO
    for d in factura.detalles_factura:
        dict_d = d.to_dict()
        producto = db.session.get(Producto, d.producto_id)
        dict_d['nombre'] = producto.nombre if producto else 'Repuesto desconocido'
        detalles_con_nombre.append(dict_d)
    
    datos['detalles'] = detalles_con_nombre
    return jsonify({'exito': True, 'datos': datos}), 200


@app.route('/api/facturas/<int:id>/pdf', methods=['GET'])
def descargar_factura_pdf(id):
    """Genera y descarga el comprobante PDF de una factura individual."""
    try:
        from flask import send_file
        from comprobantes import generar_factura_pdf
        factura = db.session.get(Factura, id)
        if not factura:
            return respuesta_error('Factura no encontrada', 404)
        ruta = generar_factura_pdf(factura)
        return send_file(ruta, as_attachment=True, download_name=f'{factura.numero_factura}.pdf')
    except Exception as e:
        return respuesta_error(f'No se pudo generar el PDF: {e}', 500)


@app.route('/api/facturas/<int:id>/hacienda', methods=['GET'])
def estado_hacienda_factura(id):
    """Consulta el estado de la factura en Hacienda (local + remoto si aplica)."""
    factura = db.session.get(Factura, id)
    if not factura:
        return respuesta_error('Factura no encontrada', 404)

    info = {
        'factura_id': factura.id,
        'numero_factura': factura.numero_factura,
        'clave_hacienda': factura.clave_hacienda,
        'consecutivo_hacienda': factura.consecutivo_hacienda,
        'estado_hacienda': factura.estado_hacienda,
        'mensaje_hacienda': factura.mensaje_hacienda,
        'fecha_envio_hacienda': factura.fecha_envio_hacienda.isoformat() if factura.fecha_envio_hacienda else None,
    }

    # Si está enviado y configurado, consultar estado remoto en Hacienda
    if HACIENDA_HABILITADA and factura.clave_hacienda and factura.estado_hacienda in ('enviado', 'procesando'):
        try:
            from hacienda import EmisorHacienda
            remoto = EmisorHacienda().consultar_estado(factura.clave_hacienda)
            ind = remoto.get('ind_estado')
            if ind:
                mapa = {'aceptado': 'aceptado', 'rechazado': 'rechazado', 'recibido': 'procesando', 'procesando': 'procesando'}
                factura.estado_hacienda = mapa.get(ind, factura.estado_hacienda)
                factura.mensaje_hacienda = f"Estado Hacienda: {ind}"
                db.session.commit()
                info['estado_hacienda'] = factura.estado_hacienda
                info['mensaje_hacienda'] = factura.mensaje_hacienda
            info['consulta_remota'] = remoto
        except Exception as e:
            info['error_consulta'] = str(e)

    return jsonify({'exito': True, 'datos': info}), 200


@app.route('/api/facturas/<int:id>/reenviar-hacienda', methods=['POST'])
def reenviar_hacienda_factura(id):
    """Reintenta la emisión a Hacienda de una factura (error o no_enviado)."""
    factura = db.session.get(Factura, id)
    if not factura:
        return respuesta_error('Factura no encontrada', 404)

    if not HACIENDA_HABILITADA or not hacienda_disponible():
        return respuesta_error('Hacienda no está configurado en el servidor', 400)

    emitir_factura_async(app, socketio, factura.id)
    return jsonify({'exito': True, 'mensaje': 'Reenvío a Hacienda iniciado'}), 202


@app.route('/api/hacienda/estado', methods=['GET'])
def obtener_estado_hacienda():
    """Devuelve el estado del switch global de Hacienda y si está configurado."""
    activo = Configuracion.obtener_bool('hacienda_activo', default=True)
    configurado = HACIENDA_HABILITADA and hacienda_disponible() if HACIENDA_HABILITADA else False
    return jsonify({
        'exito': True,
        'datos': {
            'activo': activo,            # switch global on/off
            'modulo_disponible': HACIENDA_HABILITADA,
            'configurado': configurado,  # hay credenciales + certificado
        }
    }), 200


@app.route('/api/hacienda/toggle', methods=['POST'])
def toggle_hacienda():
    """Activa/desactiva el envío a Hacienda globalmente (switch)."""
    datos = request.get_json(silent=True) or {}
    activo = datos.get('activo')
    if activo is None:
        # Si no se especifica, alterna el valor actual
        activo = not Configuracion.obtener_bool('hacienda_activo', default=True)
    activo = bool(activo)
    Configuracion.establecer('hacienda_activo', 'true' if activo else 'false')
    db.session.commit()
    socketio.emit('hacienda_toggle', {'activo': activo})
    return jsonify({
        'exito': True,
        'mensaje': f"Facturación electrónica {'ACTIVADA' if activo else 'DESACTIVADA'}",
        'datos': {'activo': activo}
    }), 200


@app.route('/api/facturas/<int:id>', methods=['PUT'])
def actualizar_factura(id):
    """Actualizar factura con manejo de stock"""
    try:
        factura = db.session.get(Factura, id)
        if not factura:
            return respuesta_error('Factura no encontrada', 404)
        
        datos = obtener_json_dict()
        
        # Validar empleado si se proporciona
        if 'empleado_id' in datos and datos['empleado_id']:
            empleado = db.session.get(Empleado, datos['empleado_id'])
            if not empleado or not empleado.activo:
                return respuesta_error('Empleado no válido o inactivo', 400)
        
        # 1. DEVOLVER STOCK PREVIO
        detalles_viejos = DetalleFactura.query.filter_by(factura_id=id).all()
        for dv in detalles_viejos:
            p = db.session.get(Producto, dv.producto_id)
            if p: p.cantidad += dv.cantidad

        # 2. Actualizar campos
        if 'cliente' in datos: factura.cliente = datos['cliente']
        if 'placa' in datos: factura.placa = datos['placa']
        if 'costo_mecanica' in datos:
            factura.costo_mecanica = float(datos['costo_mecanica'])
            if factura.costo_mecanica < 0:
                db.session.rollback()
                return respuesta_error('costo_mecanica no puede ser negativo', 400)
        if 'empleado_id' in datos: factura.empleado_id = datos['empleado_id']
        if 'metodo_pago' in datos:
            factura.metodo_pago = str(datos['metodo_pago']).strip().lower()
            if factura.metodo_pago not in {'efectivo', 'tarjeta', 'sinpe', 'transferencia'}:
                db.session.rollback()
                return respuesta_error('Método de pago no válido', 400)

        # 3. Nuevos detalles
        if 'detalles' in datos:
            if not isinstance(datos['detalles'], list):
                return respuesta_error('El campo "detalles" debe ser una lista', 400)
            DetalleFactura.query.filter_by(factura_id=id).delete()
            total_repuestos = 0
            for d in datos['detalles']:
                if not isinstance(d, dict):
                    db.session.rollback()
                    return respuesta_error('Cada detalle debe ser un objeto con producto_id y cantidad', 400)

                producto_id = d.get('producto_id')
                cantidad = d.get('cantidad')
                if producto_id is None or cantidad is None:
                    db.session.rollback()
                    return respuesta_error('Cada detalle requiere "producto_id" y "cantidad"', 400)

                try:
                    cantidad = int(cantidad)
                except (TypeError, ValueError):
                    db.session.rollback()
                    return respuesta_error('La cantidad debe ser un número entero', 400)
                if cantidad <= 0:
                    db.session.rollback()
                    return respuesta_error('La cantidad debe ser mayor que 0', 400)

                producto = db.session.get(Producto, producto_id)
                if not producto or producto.cantidad < cantidad:
                    db.session.rollback()
                    return respuesta_error(f'No hay stock de {producto.nombre if producto else "ID "+str(producto_id)}', 400)

                precio = d.get('precio_unitario', producto.precio)
                try:
                    precio = float(precio)
                except (TypeError, ValueError):
                    db.session.rollback()
                    return respuesta_error('El precio_unitario debe ser un número', 400)
                if precio < 0:
                    db.session.rollback()
                    return respuesta_error('El precio_unitario no puede ser negativo', 400)

                try:
                    descuento_linea = float(d.get('descuento', 0) or 0)
                except (TypeError, ValueError):
                    db.session.rollback()
                    return respuesta_error('El descuento de línea debe ser numérico', 400)
                subtotal_bruto = cantidad * precio
                if descuento_linea < 0 or descuento_linea > subtotal_bruto:
                    db.session.rollback()
                    return respuesta_error('El descuento de línea no puede superar el subtotal', 400)

                producto.cantidad -= cantidad
                subtotal = subtotal_bruto - descuento_linea

                nuevo_detalle = DetalleFactura(
                    factura_id=id, producto_id=producto_id,
                    cantidad=cantidad, precio_unitario=precio,
                    descuento=descuento_linea, subtotal=subtotal
                )
                db.session.add(nuevo_detalle)
                total_repuestos += subtotal
            
            subtotal_general = total_repuestos + factura.costo_mecanica
            try:
                descuento_general = float(datos.get('descuento', factura.descuento or 0) or 0)
            except (TypeError, ValueError):
                db.session.rollback()
                return respuesta_error('descuento debe ser un número', 400)
            if descuento_general < 0 or descuento_general > subtotal_general:
                db.session.rollback()
                return respuesta_error('El descuento general no puede superar el subtotal', 400)

            # IVA configurable: usa el que envíe la app; si no viene,
            # conserva la tasa original de la factura; último recurso: 13%.
            if 'iva_porcentaje' in datos:
                try:
                    iva_porcentaje = float(datos['iva_porcentaje'])
                except (TypeError, ValueError):
                    db.session.rollback()
                    return respuesta_error('iva_porcentaje debe ser un número', 400)
                if iva_porcentaje < 0 or iva_porcentaje > 100:
                    db.session.rollback()
                    return respuesta_error('iva_porcentaje debe estar entre 0 y 100', 400)
            else:
                base_anterior = (factura.total or 0) - (factura.impuesto or 0)
                if base_anterior > 0 and factura.impuesto is not None:
                    iva_porcentaje = (factura.impuesto / base_anterior) * 100
                else:
                    iva_porcentaje = 13.0

            subtotal_neto = subtotal_general - descuento_general
            factura.subtotal = subtotal_general
            factura.descuento = descuento_general
            factura.impuesto = subtotal_neto * (iva_porcentaje / 100)
            factura.total = subtotal_neto + factura.impuesto
            try:
                efectivo_recibido = float(datos.get('efectivo_recibido', factura.efectivo_recibido or 0) or 0)
            except (TypeError, ValueError):
                db.session.rollback()
                return respuesta_error('efectivo_recibido debe ser un número', 400)
            if factura.metodo_pago == 'efectivo' and efectivo_recibido < factura.total:
                db.session.rollback()
                return respuesta_error('El efectivo recibido es menor que el total', 400)
            factura.efectivo_recibido = efectivo_recibido
            factura.cambio = max(0, efectivo_recibido - factura.total) if factura.metodo_pago == 'efectivo' else 0
        
        db.session.commit()
        socketio.emit('factura_actualizada', factura.to_dict())
        return jsonify({'exito': True, 'datos': factura.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/facturas/trabajos-pendientes', methods=['GET'])
def obtener_trabajos_pendientes():
    """Obtener lista de trabajos de taller pendientes (no completados)"""
    try:
        trabajos = Factura.query.filter_by(
            tipo='trabajo'
        ).filter(
            Factura.estado.notin_(['completada', 'cancelada'])
        ).order_by(Factura.fecha.desc()).all()
        
        return jsonify({
            'exito': True,
            'datos': [f.to_dict() for f in trabajos]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/facturas/trabajos-pendientes/<int:empleado_id>', methods=['GET'])
def obtener_trabajos_pendientes_empleado(empleado_id):
    """Obtener trabajos pendientes asignados a un empleado específico"""
    try:
        # Validar que el empleado exista y esté activo
        empleado = db.session.get(Empleado, empleado_id)
        if not empleado or not empleado.activo:
            return respuesta_error('Empleado no encontrado o inactivo', 404)
        
        trabajos = Factura.query.filter_by(
            tipo='trabajo',
            empleado_id=empleado_id
        ).filter(
            Factura.estado.notin_(['completada', 'cancelada'])
        ).order_by(Factura.fecha.desc()).all()
        
        return jsonify({
            'exito': True,
            'datos': [f.to_dict() for f in trabajos]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/facturas/<int:id>/estado', methods=['PUT'])
def actualizar_estado_trabajo(id):
    """Cambia el estado de una orden de taller sin borrar su historial."""
    estados = {
        'recibido', 'diagnostico', 'esperando_repuestos', 'en_reparacion',
        'listo_entrega', 'completada', 'cancelada'
    }
    try:
        factura = db.session.get(Factura, id)
        if not factura or factura.tipo != 'trabajo':
            return respuesta_error('Trabajo no encontrado', 404)
        datos = obtener_json_dict()
        estado = str(datos.get('estado', '')).strip().lower()
        if estado not in estados:
            return respuesta_error('Estado no válido', 400)
        if factura.estado == 'completada' and estado != 'completada':
            return respuesta_error('Un trabajo completado debe reabrirse manualmente', 400)
        factura.estado = estado
        if datos.get('notas') is not None:
            factura.notas = str(datos['notas'])
        db.session.commit()
        socketio.emit('factura_actualizada', factura.to_dict())
        return jsonify({'exito': True, 'datos': factura.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/facturas/<int:id>/finalizar', methods=['POST'])
def finalizar_trabajo(id):
    """Finalizar trabajo de taller"""
    try:
        factura = db.session.get(Factura, id)
        if not factura: return respuesta_error('No encontrada', 404)

        if factura.estado == 'completada':
            return respuesta_error('El trabajo ya ha sido finalizado', 400)

        factura.estado = 'completada'

        # Calcular puntos al finalizar
        puntos_ganados = int(factura.total // 10000)

        # Puntos para el cliente
        if factura.cliente_id:
            cliente = db.session.get(Cliente, factura.cliente_id)
            if cliente:
                factura.puntos_ganados = puntos_ganados
                cliente.puntos_acumulados += puntos_ganados
                cliente.total_compras += factura.total
                cliente.fecha_ultima_compra = datetime.utcnow()

        # Puntos para el empleado (Mecanico)
        if factura.empleado_id:
            empleado = db.session.get(Empleado, factura.empleado_id)
            if empleado:
                factura.puntos_ganados_empleado = puntos_ganados
                empleado.puntos_acumulados += puntos_ganados

        db.session.commit()
        socketio.emit('factura_actualizada', factura.to_dict())
        return jsonify({
            'exito': True,
            'mensaje': 'Trabajo cobrado exitosamente',
            'puntos_ganados': puntos_ganados
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/facturas/<int:id>', methods=['DELETE'])
def eliminar_factura(id):
    """Eliminar factura con LÓGICA DE STOCK SEGÚN ESTADO"""
    try:
        factura = db.session.get(Factura, id)
        if not factura: return respuesta_error('No encontrada', 404)
        
        # LÓGICA: devolver stock para cualquier orden que aún no fue cobrada.
        if factura.estado not in ('completada', 'cancelada'):
            detalles = DetalleFactura.query.filter_by(factura_id=id).all()
            for d in detalles:
                p = db.session.get(Producto, d.producto_id)
                if p: p.cantidad += d.cantidad
        
        # Conservamos la orden para auditoría: cancelar no borra historial.
        factura.estado = 'cancelada'
        factura.notas = (factura.notas or '') + '\nOrden cancelada/anulada.'
        db.session.commit()
        socketio.emit('factura_actualizada', factura.to_dict())
        return jsonify({'exito': True, 'mensaje': 'Orden cancelada', 'datos': factura.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


# ============ SOCKETIO EVENTOS ============

@socketio.on('connect')
def handle_connect():
    print(f"Cliente conectado: {request.sid}")
    emit('conexion_exitosa', {'mensaje': 'Conectado al servidor'})

@socketio.on('disconnect')
def handle_disconnect():
    print(f"Cliente desconectado: {request.sid}")


# ============ RUTAS API - REPORTES Y ANALYTICS ============

@app.route('/api/reportes/dashboard', methods=['GET'])
def obtener_dashboard():
    try:
        from analytics import DashboardExecutivo
        dias = request.args.get('dias', 30, type=int)
        kpis = DashboardExecutivo.calcular_kpis(db, dias=dias)
        return jsonify({'exito': True, 'datos': kpis}), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/dashboard/pdf', methods=['GET'])
def descargar_dashboard_pdf():
    try:
        from analytics import DashboardExecutivo
        from reportes import GeneradorReportesPDF
        from flask import send_file
        dias = request.args.get('dias', 30, type=int)
        kpis = DashboardExecutivo.calcular_kpis(db, dias=dias)
        filename = GeneradorReportesPDF.reporte_dashboard(kpis)
        return send_file(filename, as_attachment=True, 
                        download_name=f"dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/dashboard/excel', methods=['GET'])
def descargar_dashboard_excel():
    try:
        from analytics import DashboardExecutivo
        from reportes import GeneradorReportesExcel
        from flask import send_file
        dias = request.args.get('dias', 30, type=int)
        kpis = DashboardExecutivo.calcular_kpis(db, dias=dias)
        filename = GeneradorReportesExcel.crear_workbook_dashboard(kpis)
        if filename:
            return send_file(filename, as_attachment=True,
                            download_name=f"dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
        else:
            return jsonify({'exito': False, 'error': 'Excel no disponible'}), 500
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/ventas/periodo', methods=['GET'])
def reporte_ventas_periodo():
    try:
        from analytics import ReportesVentas
        from datetime import datetime, timedelta
        dias = request.args.get('dias', 30, type=int)
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        reporte = ReportesVentas.ventas_por_periodo(db, fecha_inicio, fecha_fin)
        return jsonify({'exito': True, 'datos': reporte}), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/ventas/metodos-pago', methods=['GET'])
def reporte_ventas_metodos():
    try:
        from analytics import ReportesVentas
        from datetime import datetime, timedelta
        dias = request.args.get('dias', 30, type=int)
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        reporte = ReportesVentas.ventas_por_metodo_pago(db, fecha_inicio, fecha_fin)
        return jsonify({'exito': True, 'datos': reporte}), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/inventario/abc', methods=['GET'])
def reporte_inventario_abc():
    try:
        from analytics import AnalisisInventario
        analisis = AnalisisInventario.analisis_abc(db)
        return jsonify({'exito': True, 'datos': analisis}), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/inventario/abc/pdf', methods=['GET'])
def descargar_abc_pdf():
    try:
        from analytics import AnalisisInventario
        from reportes import GeneradorReportesPDF
        from flask import send_file
        analisis = AnalisisInventario.analisis_abc(db)
        filename = GeneradorReportesPDF.reporte_inventario_abc(analisis)
        return send_file(filename, as_attachment=True,
                        download_name=f"analisis_abc_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/inventario/rotacion', methods=['GET'])
def reporte_rotacion_inventario():
    try:
        from analytics import AnalisisInventario
        dias = request.args.get('dias', 90, type=int)
        analisis = AnalisisInventario.rotacion_inventario(db, dias=dias)
        return jsonify({'exito': True, 'datos': analisis}), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/inventario/bajo-stock', methods=['GET'])
def reporte_bajo_stock():
    try:
        from analytics import AnalisisInventario
        limite = request.args.get('limite', 5, type=int)
        reporte = AnalisisInventario.productos_bajo_stock(db, limite=limite)
        return jsonify({'exito': True, 'datos': reporte}), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/productos-vendidos', methods=['GET'])
def productos_mas_vendidos():
    try:
        from analytics import ProductosMasVendidos
        from datetime import datetime, timedelta
        dias = request.args.get('dias', 30, type=int)
        limite = request.args.get('limite', 20, type=int)
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        ranking = ProductosMasVendidos.ranking_productos(db, fecha_inicio, fecha_fin, limite=limite)
        return jsonify({'exito': True, 'datos': ranking}), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/productos-vendidos/pdf', methods=['GET'])
def descargar_productos_vendidos_pdf():
    try:
        from analytics import ProductosMasVendidos
        from reportes import GeneradorReportesPDF
        from flask import send_file
        from datetime import datetime, timedelta
        dias = request.args.get('dias', 30, type=int)
        limite = request.args.get('limite', 20, type=int)
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        reporte = ProductosMasVendidos.ranking_productos(db, fecha_inicio, fecha_fin, limite=limite)
        filename = GeneradorReportesPDF.reporte_productos_vendidos(reporte)
        return send_file(filename, as_attachment=True,
                        download_name=f"productos_vendidos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/productos-vendidos/excel', methods=['GET'])
def descargar_productos_vendidos_excel():
    try:
        from analytics import ProductosMasVendidos
        from reportes import GeneradorReportesExcel
        from flask import send_file
        from datetime import datetime, timedelta
        dias = request.args.get('dias', 30, type=int)
        limite = request.args.get('limite', 20, type=int)
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        reporte = ProductosMasVendidos.ranking_productos(db, fecha_inicio, fecha_fin, limite=limite)
        filename = GeneradorReportesExcel.crear_workbook_productos_vendidos(reporte)
        if filename:
            return send_file(filename, as_attachment=True,
                            download_name=f"productos_vendidos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
        else:
            return jsonify({'exito': False, 'error': 'Excel no disponible'}), 500
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/prediccion-demanda/<int:producto_id>', methods=['GET'])
def prediccion_demanda(producto_id):
    try:
        from analytics import PrediccionDemanda
        periodos = request.args.get('periodos', 30, type=int)
        dias_proyeccion = request.args.get('dias_proyeccion', 7, type=int)
        prediccion = PrediccionDemanda.promedio_movil(db, producto_id, periodos=periodos, 
                                                       dias_proyeccion=dias_proyeccion)
        return jsonify({'exito': True, 'datos': prediccion}), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/exportar/csv/<tipo>', methods=['GET'])
def exportar_csv(tipo):
    try:
        from reportes import ExportadorCSV
        from flask import send_file
        if tipo == 'productos':
            productos = Producto.query.filter_by(activo=True).all()
            filename = ExportadorCSV.exportar_productos(productos)
        elif tipo == 'facturas':
            facturas = Factura.query.all()
            filename = ExportadorCSV.exportar_facturas(facturas)
        else:
            return jsonify({'exito': False, 'error': 'Tipo de exportación no válido'}), 400
        return send_file(filename, as_attachment=True, 
                        download_name=f"{tipo}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/empleados/productividad', methods=['GET'])
def reporte_productividad_empleados():
    """Reporte de productividad de empleados"""
    try:
        from datetime import datetime, timedelta
        from sqlalchemy import func
        
        dias = request.args.get('dias', 30, type=int)
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        
        # Consulta para obtener trabajos completados por empleado
        resultados = db.session.query(
            Empleado.id,
            Empleado.nombre,
            Empleado.apellido,
            func.count(Factura.id).label('total_trabajos'),
            func.sum(Factura.costo_mecanica).label('total_mano_obra'),
            func.sum(Factura.total).label('total_facturado'),
            Empleado.puntos_acumulados
        ).outerjoin(
            Factura, Empleado.id == Factura.empleado_id
        ).filter(
            Factura.tipo == 'trabajo',
            Factura.estado == 'completada',
            Factura.fecha >= fecha_inicio,
            Factura.fecha <= fecha_fin
        ).group_by(
            Empleado.id, Empleado.nombre, Empleado.apellido, Empleado.puntos_acumulados
        ).order_by(
            func.count(Factura.id).desc()
        ).all()
        
        reporte = []
        for r in resultados:
            reporte.append({
                'empleado_id': r.id,
                'nombre': f"{r.nombre} {r.apellido}",
                'total_trabajos': r.total_trabajos or 0,
                'total_mano_obra': float(r.total_mano_obra or 0),
                'total_facturado': float(r.total_facturado or 0),
                'puntos_totales': r.puntos_acumulados or 0,
                'promedio_por_trabajo': float((r.total_facturado or 0) / max(r.total_trabajos or 1, 1))
            })
        
        return jsonify({
            'exito': True,
            'periodo_dias': dias,
            'datos': reporte
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/empleados/<int:empleado_id>/trabajos', methods=['GET'])
def reporte_trabajos_empleado(empleado_id):
    """Obtener historial de trabajos de un empleado específico"""
    try:
        from datetime import datetime, timedelta
        
        # Validar empleado
        empleado = db.session.get(Empleado, empleado_id)
        if not empleado:
            return respuesta_error('Empleado no encontrado', 404)
        
        dias = request.args.get('dias', 90, type=int)
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        
        trabajos = Factura.query.filter(
            Factura.empleado_id == empleado_id,
            Factura.tipo == 'trabajo',
            Factura.fecha >= fecha_inicio
        ).order_by(Factura.fecha.desc()).all()
        
        return jsonify({
            'exito': True,
            'empleado': empleado.to_dict(),
            'periodo_dias': dias,
            'total_trabajos': len(trabajos),
            'datos': [t.to_dict() for t in trabajos]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


# ============ RUTAS DE UTILIDAD ============

@app.route('/api/estadisticas', methods=['GET'])
def obtener_estadisticas():
    try:
        total_productos = Producto.query.filter_by(activo=True).count()
        productos_bajo_stock = Producto.query.filter(Producto.activo == True, Producto.cantidad < 5).count()
        
        # FILTRO: Solo facturas completadas para el conteo global
        total_facturas = Factura.query.filter_by(estado='completada').count()
        
        from sqlalchemy import func
        from datetime import datetime, timedelta
        hace_treinta = datetime.utcnow() - timedelta(days=30)
        
        # FILTRO: Sumar total solo de facturas completadas
        ventas_mes = db.session.query(func.sum(Factura.total)).filter(
            Factura.fecha >= hace_treinta,
            Factura.estado == 'completada'
        ).scalar() or 0
        
        return jsonify({
            'exito': True, 
            'datos': {
                'total_productos': total_productos, 
                'productos_bajo_stock': productos_bajo_stock, 
                'total_facturas': total_facturas, 
                'ventas_mes': float(ventas_mes)
            }
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'exito': True, 'estado': 'servidor activo'}), 200


@app.route('/api/network', methods=['GET'])
def network_info():
    """Información para configurar clientes en la misma red local."""
    port = int(os.getenv('SERVER_PORT', 5000))
    ip = obtener_ip_local()
    return jsonify({
        'exito': True,
        'datos': {
            'ip': ip,
            'puerto': port,
            'url': f'http://{ip}:{port}',
            'url_api': f'http://{ip}:{port}/api',
            'version': '1.0.0',
        }
    }), 200


@app.route('/api/version', methods=['GET'])
def version_servidor():
    return jsonify({'exito': True, 'version': '1.0.0'}), 200


@app.route('/api/actualizacion', methods=['GET'])
def comprobar_actualizacion():
    """Devuelve metadatos de actualización configurables por entorno."""
    return jsonify({
        'exito': True,
        'datos': {
            'version_actual': '1.0.0',
            'version_disponible': os.getenv('APP_VERSION_DISPONIBLE', '1.0.0'),
            'descarga_windows': os.getenv('APP_DESCARGA_WINDOWS', ''),
            'descarga_android': os.getenv('APP_DESCARGA_ANDROID', ''),
            'notas': os.getenv('APP_NOTAS_ACTUALIZACION', ''),
        }
    }), 200


@app.route('/api/respaldo', methods=['POST'])
def crear_respaldo_api():
    """Crea una copia de seguridad de la BD sin interrumpir el servidor."""
    try:
        from respaldo import crear_respaldo, limpiar_respaldos
        ruta = crear_respaldo()
        limpiar_respaldos(30)
        return jsonify({'exito': True, 'mensaje': 'Respaldo creado', 'archivo': os.path.basename(ruta)}), 201
    except Exception as e:
        return respuesta_error(f'No se pudo crear el respaldo: {e}', 500)


# ============ ERROR HANDLERS ============

@app.errorhandler(404)
def no_encontrado(error):
    # Mensaje específico si Flask adjuntó una descripción (p.ej. get_or_404), genérico si no
    desc = getattr(error, 'description', None)
    mensaje = desc if desc and desc != 'The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.' else 'Recurso no encontrado'
    return jsonify({'exito': False, 'error': mensaje}), 404

@app.errorhandler(500)
def error_interno(error):
    return jsonify({'exito': False, 'error': 'Error interno del servidor'}), 500


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        migrar_ventas(db)
        try:
            from respaldo import crear_respaldo, limpiar_respaldos
            crear_respaldo()
            limpiar_respaldos(30)
            print("[OK] Respaldo automático creado")
        except Exception as e:
            print(f"[AVISO] No se pudo crear respaldo automático: {e}")
        print("[OK] Base de datos inicializada y migrada")

    port = int(os.getenv('SERVER_PORT', 5000))
    host = os.getenv('SERVER_HOST', '0.0.0.0')
    ip_local = obtener_ip_local()

    print("=" * 56)
    print("  SERVIDOR TALLER HERMANOS UGALDE")
    print("=" * 56)
    print(f"  En esta PC:        http://127.0.0.1:{port}")
    print(f"  Celulares/tablets: http://{ip_local}:{port}")
    print(f"  Panel web:         http://{ip_local}:{port}/dashboard")
    print("-" * 56)
    print("  En la app movil, configure la IP del servidor como:")
    print(f"     {ip_local}:{port}")
    print("  (Los celulares deben estar en la misma red WiFi)")
    print("=" * 56)

    socketio.run(app, host=host, port=port, debug=False, allow_unsafe_werkzeug=True)
