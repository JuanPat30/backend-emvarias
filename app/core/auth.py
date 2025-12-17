import jwt
import datetime
from flask import request, jsonify, g
from functools import wraps
from app.config import Config

def generate_token(username):
    """
    Genera un token JWT para el usuario dado.
    Expira en 24 horas.
    """
    payload = {
        'sub': username,
        'iat': datetime.datetime.utcnow(),
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }
    
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm='HS256')

def require_auth(f):
    """
    Decorador para proteger rutas con JWT local.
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
            # Verificar el token usando PyJWT y la clave secreta
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            g.user = payload['sub'] # Guardar usuario en el contexto global
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "El token ha expirado"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Token inválido"}), 401
        except Exception as e:
            return jsonify({"error": f"Error de autenticación: {str(e)}"}), 500

        return f(*args, **kwargs)
    return decorated_function
