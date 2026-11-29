from pathlib import Path

path = Path("app/engine.py")
code = path.read_text(encoding="utf-8")

if "import unicodedata" not in code:
    code = code.replace("import re\n", "import re\nimport unicodedata\n")

marker = "        if self._sensitive(message):"

replacement = r'''        normalized_message = "".join(
            c for c in unicodedata.normalize("NFKD", message.lower())
            if not unicodedata.combining(c)
        )

        credential_detected = bool(re.search(
            r"\b(?:contrasena|password|clave|nip|otp|cvv|clabe|token)"
            r"\s*(?:es\b|[:=])\s*\S+",
            normalized_message
        ))

        if self._sensitive(message) or credential_detected:'''

if marker not in code:
    raise RuntimeError("No se encontro el bloque original de seguridad")

code = code.replace(marker, replacement, 1)

marker = "        transformed = self.vectorizer.transform([message])"

replacement = r'''        domain_pattern = (
            r"\b(?:ventas?|cobros?|cobr\w*|pagos?|pag\w*|"
            r"terminal\w*|tpv|pos|tarjeta\w*|lector\w*|"
            r"deposit\w*|abon\w*|liquid\w*|concili\w*|"
            r"cierre\w*|corte\w*|importe\w*|saldo\w*|"
            r"contracargo\w*|disputa\w*|impugn\w*|cargo\w*|"
            r"reembols\w*|devolu\w*|devolv\w*|reintegr\w*|"
            r"dinero|compr\w*|comision\w*|tarifa\w*|"
            r"factur\w*|fiscal\w*|cfdi|xml|"
            r"portal\w*|credencial\w*|usuario\w*|"
            r"contrasena\w*|cuenta\w*|acceso\w*|"
            r"sesion\w*|report\w*|transaccion\w*|"
            r"operacion\w*|sucursal\w*|comercio\w*|"
            r"negocio\w*|afili\w*|fraude\w*|"
            r"soporte|asesor\w*|ejecutivo\w*|"
            r"representante\w*|agente\w*|ticket\w*|"
            r"atencion|wifi|internet|red|conexion|"
            r"humano\w*|especializ\w*|actividad sospechosa)\b"
        )

        if not re.search(domain_pattern, normalized_message):
            return {
                "respuesta": "Consulta fuera del alcance del asistente de comercios. Utiliza los canales oficiales de soporte.",
                "tema": None,
                "confianza": 0.0,
                "accion": "escalar",
                "fuente": None,
            }

        transformed = self.vectorizer.transform([message])'''

if marker not in code:
    raise RuntimeError("No se encontro el bloque de inferencia")

code = code.replace(marker, replacement, 1)

path.write_text(code, encoding="utf-8")

print("CONTROL DE CREDENCIALES: ACTUALIZADO")
print("CONTROL DE DOMINIO: ACTUALIZADO")
print("MOTOR OPTIMIZADO")
