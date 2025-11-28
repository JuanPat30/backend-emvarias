import firebase_admin
from firebase_admin import credentials, auth
from flask import request, jsonify, g
from functools import wraps
from app.config import Config
import os

# Inicializar Firebase Admin SDK
# Se hace de manera condicional para no romper la app si falta la config en desarrollo temprano,
# pero se advertirá o fallará al intentar usar autenticación.
try:
    if Config.FIREBASE_CREDENTIALS_PATH and os.path.exists(Config.FIREBASE_CREDENTIALS_PATH):
        cred = credentials.Certificate(Config.FIREBASE_CREDENTIALS_PATH)
        firebase_admin.initialize_app(cred)
    else:
        print("ADVERTENCIA: FIREBASE_CREDENTIALS_PATH no configurado o archivo no encontrado.")
except ValueError:
    # Evitar error si ya está inicializada la app (en reloads de Flask)
    pass

def require_auth(f):
    """
    Decorador para proteger rutas con Firebase Auth (JWT).
    Espera header: Authorization: Bearer <token>
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({"error": "Falta header de Autorización"}), 401

        parts = auth_header.split()
        if parts[0].lower() != 'bearer' or len(parts) != 2:
            return jsonify({"error": "Formato de token inválido. Use 'Bearer <token>'"}), 401

        token = parts[1]

        try:
            # Verificar el token con Firebase
            decoded_token = auth.verify_id_token(token)
            g.user = decoded_token # Guardar usuario en el contexto global
        except auth.ExpiredIdTokenError:
            return jsonify({"error": "El token ha expirado"}), 401
        except auth.RevokedIdTokenError:
            return jsonify({"error": "El token ha sido revocado"}), 401
        except auth.InvalidIdTokenError:
            return jsonify({"error": "Token inválido"}), 401
        except Exception as e:
            return jsonify({"error": f"Error de autenticación: {str(e)}"}), 500

        return f(*args, **kwargs)
    return decorated_function
