"""
Cliente de Mercado Pago (Orders API) SOLO para pruebas. Adaptado de portal/mp.py del prototipo del docente.

Mantiene sus controles: la orden debe ser de prueba (prefijo ORDTST), del vendedor de prueba configurado, en
pesos chilenos, y la dirección de pago debe ser la de mercadopago.cl. El token nunca se guarda ni se muestra.
"""
import hashlib
import hmac
from decimal import Decimal, InvalidOperation
from urllib.parse import quote, urlparse

import requests

API = 'https://api.mercadopago.com/v1/orders'


class MPError(Exception):
    """Mensaje apto para mostrar al usuario."""


def armar_solicitud(monto, referencia, concepto, retorno=''):
    if not isinstance(monto, int) or monto <= 0:
        raise MPError('Monto inválido.')
    datos = {'type': 'online', 'processing_mode': 'manual', 'total_amount': str(monto),
             'external_reference': str(referencia),
             'items': [{'title': concepto, 'quantity': 1, 'unit_price': str(monto)}]}
    if retorno:
        datos['config'] = {'online': {'success_url': retorno, 'failure_url': retorno, 'pending_url': retorno,
                                      'auto_return': 'all'}}
    return datos


def _llamar(token, metodo, url, **opciones):
    if not token:
        raise MPError('Falta MP_ACCESS_TOKEN (de prueba) en el .env.')
    encabezados = {'Authorization': 'Bearer ' + token, 'Accept': 'application/json', **opciones.pop('headers', {})}
    try:
        r = requests.request(metodo, url, headers=encabezados, timeout=20, allow_redirects=False, **opciones)
        if r.status_code not in (200, 201):
            raise MPError(f'Mercado Pago respondió HTTP {r.status_code}. Intenta nuevamente en unos minutos.')
        datos = r.json()
    except ValueError as e:  # incluye requests.JSONDecodeError
        raise MPError('La respuesta de Mercado Pago no es válida.') from e
    except requests.RequestException as e:
        raise MPError('No se pudo conectar con Mercado Pago. Puedes reintentar: no se duplicará la orden.') from e
    if not isinstance(datos, dict):
        raise MPError('La respuesta de Mercado Pago no es válida.')
    return datos


def _exigir_prueba(datos, vendedor):
    if (not vendedor or str(datos.get('user_id')) != str(vendedor)
            or not str(datos.get('id', '')).startswith('ORDTST') or datos.get('currency') != 'CLP'):
        raise MPError('La respuesta no corresponde a la cuenta de prueba configurada. No se abrirá el pago.')


def crear(token, vendedor, solicitud, clave):
    """Crea la orden. Con la misma clave de idempotencia, Mercado Pago devuelve la misma orden."""
    if not vendedor:
        raise MPError('Falta MP_TEST_USER_ID (vendedor de prueba) en el .env.')
    datos = _llamar(token, 'POST', API, json=solicitud, headers={'X-Idempotency-Key': str(clave)})
    _exigir_prueba(datos, vendedor)
    url = urlparse(datos.get('checkout_url') or '')
    if url.scheme != 'https' or url.hostname != 'www.mercadopago.cl' or url.username or url.password:
        raise MPError('Mercado Pago entregó una dirección de pago inesperada.')
    return datos


def consultar(token, vendedor, mp_id):
    if not mp_id.startswith('ORDTST'):
        raise MPError('Solo se admiten órdenes de prueba.')
    datos = _llamar(token, 'GET', API + '/' + quote(mp_id, safe=''))
    _exigir_prueba(datos, vendedor)
    if datos['id'] != mp_id:
        raise MPError('Mercado Pago respondió por otra orden.')
    return datos


def acreditada(datos, mp_id, referencia, monto):
    """Verdadero solo si todo coincide: orden, referencia, moneda, estado y montos."""
    try:
        return (datos.get('id') == mp_id and datos.get('external_reference') == str(referencia)
                and datos.get('currency') == 'CLP' and datos.get('status') == 'processed'
                and datos.get('status_detail') == 'accredited'
                and Decimal(str(datos.get('total_amount'))) == Decimal(monto)
                and Decimal(str(datos.get('total_paid_amount'))) == Decimal(monto))
    except (InvalidOperation, ValueError, TypeError):
        return False


def firma_valida(secreto, firma, id_solicitud, id_dato):
    if not all((secreto, firma, id_solicitud, id_dato)):
        return False
    partes = dict(p.strip().split('=', 1) for p in firma.split(',') if '=' in p)
    if not partes.get('ts', '').isdigit() or not partes.get('v1'):
        return False
    texto = f'id:{id_dato.lower()};request-id:{id_solicitud};ts:{partes["ts"]};'
    esperada = hmac.new(secreto.encode(), texto.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperada, partes['v1'])
