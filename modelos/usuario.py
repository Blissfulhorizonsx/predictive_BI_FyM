import hashlib
import os
from basededatos.conn import Conex


def _hashear_contrasena(contrasena, salt=None):
    if salt is None:
        salt = os.urandom(16)
    hash_bytes = hashlib.pbkdf2_hmac(
        "sha256", contrasena.encode("utf-8"), salt, 100_000
    )
    return f"{salt.hex()}:{hash_bytes.hex()}"


def _verificar_contrasena(contrasena, hash_guardado):
    try:
        salt_hex, _ = hash_guardado.split(":")
        salt = bytes.fromhex(salt_hex)
        return _hashear_contrasena(contrasena, salt) == hash_guardado
    except ValueError:
        return False


def registrar_usuario(nombre_usuario, contrasena):
    if not nombre_usuario or not contrasena:
        return None

    conexion = Conex()
    if conexion is None:
        return None

    cursor = conexion.cursor()
    try:
        cursor.execute(
            "SELECT id_usuario FROM usuario WHERE nombre_usuario = %s",
            (nombre_usuario.strip(),),
        )
        if cursor.fetchone() is not None:
            return None

        password_hash = _hashear_contrasena(contrasena)
        cursor.execute(
            "INSERT INTO usuario (nombre_usuario, password_hash) VALUES (%s, %s)",
            (nombre_usuario.strip(), password_hash),
        )
        conexion.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conexion.close()


def autenticar(nombre_usuario, contrasena):
    if not nombre_usuario or not contrasena:
        return None

    conexion = Conex()
    if conexion is None:
        return None

    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id_usuario, nombre_usuario, password_hash FROM usuario WHERE nombre_usuario = %s",
            (nombre_usuario.strip(),),
        )
        usuario = cursor.fetchone()
        if usuario is None:
            return None

        if _verificar_contrasena(contrasena, usuario["password_hash"]):
            return {
                "id_usuario": usuario["id_usuario"],
                "nombre_usuario": usuario["nombre_usuario"],
            }
        return None
    finally:
        cursor.close()
        conexion.close()