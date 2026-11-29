import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
path = ROOT / "data/faq_comercios.json"

entries = json.loads(path.read_text(encoding="utf-8-sig"))

extra = {
    "liquidaciones": [
        "Cuando estara disponible el saldo de mis ventas",
        "Fecha de acreditacion de los pagos recibidos",
        "El banco aun no deposita mis ingresos",
        "Tengo pendiente el abono de mis operaciones",
        "Plazo para recibir el dinero de las tarjetas",
        "Mis cobros siguen pendientes de liquidar"
    ],
    "conciliacion": [
        "Existe un descuadre entre ingresos y depositos",
        "Como comprobar que las cantidades coinciden",
        "El importe del cierre es diferente al deposito",
        "Necesito cuadrar los movimientos de mi negocio",
        "Verificar diferencias entre cobros y abonos",
        "Comparar el saldo recibido con las ventas registradas"
    ],
    "terminal": [
        "El lector de tarjetas no tiene conexion wifi",
        "Mi dispositivo de cobro esta desconectado",
        "El equipo para cobrar no detecta internet",
        "Problemas de conectividad del lector bancario",
        "La maquina de tarjetas perdio cobertura",
        "Falla de red en el dispositivo de pagos"
    ],
    "contracargos": [
        "Un cliente impugno una transaccion",
        "El comprador desconoce un cargo realizado",
        "Como defender una operacion disputada",
        "Recibi una controversia de pago",
        "Presentar pruebas de una venta reclamada",
        "Documentacion para responder una impugnacion"
    ],
    "reembolsos": [
        "Como reintegrar el importe al comprador",
        "Necesito regresar un pago recibido",
        "El consumidor pide recuperar su dinero",
        "Procedimiento para retornar el importe de una compra",
        "Quiero anular una operacion y devolver el dinero",
        "Como restituir el pago de un cliente"
    ],
    "comisiones": [
        "Cuanto cuesta procesar pagos con tarjeta",
        "Que porcentaje cobra el banco por cada operacion",
        "Necesito conocer las tarifas del servicio",
        "Costo por aceptar pagos electronicos",
        "Que cargo aplica el adquirente a mis ventas",
        "Consultar el precio del procesamiento de pagos"
    ],
    "facturacion": [
        "Como obtener el documento fiscal de los servicios",
        "Necesito descargar el archivo XML fiscal",
        "Solicitar comprobante tributario mensual",
        "Donde encuentro el CFDI de mis gastos",
        "Obtener los archivos fiscales del adquirente",
        "Requiero el comprobante de impuestos del servicio"
    ],
    "acceso": [
        "No recuerdo las credenciales de ingreso",
        "Necesito restablecer mi clave de acceso",
        "Mi cuenta esta bloqueada y no puedo entrar",
        "Problemas para autenticarme en el portal",
        "Como desbloqueo mi usuario",
        "No consigo acceder a la plataforma"
    ],
    "reportes": [
        "Descargar un archivo con mis operaciones",
        "Obtener el listado historico de cobros",
        "Necesito exportar los movimientos del mes",
        "Consultar el registro de pagos anteriores",
        "Generar un archivo de transacciones",
        "Descargar el resumen mensual de ventas"
    ],
    "afiliacion": [
        "Necesito un equipo de cobro para otro establecimiento",
        "Voy a abrir un local y requiero una terminal",
        "Incorporar otro punto de venta al servicio",
        "Solicitar un lector para una sucursal nueva",
        "Contratar otro dispositivo para aceptar pagos",
        "Dar de alta un establecimiento adicional"
    ],
    "seguridad": [
        "Detecte actividad sospechosa en mi cuenta",
        "Una persona ingreso sin autorizacion",
        "Creo que alguien comprometio mi comercio",
        "Posible robo de credenciales bancarias",
        "Hay movimientos que no reconozco",
        "Necesito reportar un incidente de fraude"
    ],
    "contacto": [
        "Deseo recibir asistencia de un asesor",
        "Como comunicarme con un representante",
        "Quiero que me atienda un operador humano",
        "Necesito ayuda personalizada de un especialista",
        "Solicitar atencion de un ejecutivo",
        "Hablar directamente con el personal de soporte"
    ]
}

before = sum(len(e["preguntas"]) for e in entries)

for entry in entries:
    for question in extra[entry["tema"]]:
        if question not in entry["preguntas"]:
            entry["preguntas"].append(question)

path.write_text(
    json.dumps(entries, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

after = sum(len(e["preguntas"]) for e in entries)

print("AMPLIACION DE DATOS COMPLETADA")
print("Ejemplos anteriores:", before)
print("Ejemplos actuales:", after)
print("Temas:", len(entries))
