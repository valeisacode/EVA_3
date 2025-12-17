import hashlib
import requests
import json
import os
from negocio.negocio_usuarios import modificar_usuario
from negocio.negocio_usuarios import modificar_usuario
from negocio.negocio_usuarios import listar_usuarios, modificar_usuario

USUARIOS_FILE = "usuarios_locales.json"
usuarios_locales = {}  # Usuarios locales para login
usuario_logueado = None

def cargar_usuarios_locales():
    """Carga usuarios locales desde archivo JSON"""
    global usuarios_locales
    if os.path.exists(USUARIOS_FILE):
        try:
            with open(USUARIOS_FILE, 'r') as f:
                usuarios_locales = json.load(f)
            print(f"✅ Cargados {len(usuarios_locales)} usuarios locales desde archivo.")
        except:
            print("⚠️  Error cargando usuarios, iniciando vacío.")
            usuarios_locales = {}
    else:
        print("ℹ️  No hay archivo de usuarios locales, iniciando vacío.")

def guardar_usuarios_locales():
    """Guarda usuarios locales en archivo JSON"""
    try:
        with open(USUARIOS_FILE, 'w') as f:
            json.dump(usuarios_locales, f)
        # print("💾 Usuarios locales guardados.")
    except:
        print("⚠️  Error guardando usuarios locales.")

def crearusuario():
    """Crea usuario local para autenticación"""
    nombre = input("Ingrese nombre de usuario: ")
    if nombre in usuarios_locales:
        print("Usuario ya existe.")
        return
    clave = input("Ingrese contraseña: ")
    clave_encriptada = hashlib.sha256(clave.encode()).hexdigest()
    usuarios_locales[nombre] = clave_encriptada
    guardar_usuarios_locales()  # GUARDA AUTOMÁTICAMENTE
    print(f"Usuario {nombre} creado correctamente.")

def login():
    """Autentica usuario local"""
    global usuario_logueado
    nombre = input("Ingrese usuario: ")
    clave = input("Ingrese contraseña: ")
    clave_encriptada = hashlib.sha256(clave.encode()).hexdigest()
    if usuarios_locales.get(nombre) == clave_encriptada:
        usuario_logueado = nombre
        print(f"¡Bienvenido {nombre}! Login exitoso.")
        return True
    else:
        print("Credenciales incorrectas.")
        return False

def obtener_data_users_api(url):
    """Obtiene y muestra usuarios desde API"""
    respuesta = requests.get(url)
    if respuesta.status_code == 200:
        usuarios = respuesta.json()
        print("\n=== USUARIOS DE LA API ===")
        for u in usuarios:
            print(f"{u['id']} - {u['name']} ({u['email']})")
    else:
        print("Error en la solicitud GET.")

def listado_users_db():
    """Muestra usuarios locales (PERSISTENTES)"""
    if not usuarios_locales:
        print("No hay usuarios locales registrados.")
        return
    print("\n=== USUARIOS LOCALES (PERSISTENTES) ===")
    for nombre in usuarios_locales.keys():
        print(f"- {nombre}")

def crear_user_api(url):
    """Crea nuevo usuario en API y RETORNA ID"""
    nombre = input("Nombre del usuario: ")
    email = input("Email del usuario: ")
    username = input("Username: ")
    data = {
        "name": nombre,
        "email": email,
        "username": username
    }
    respuesta = requests.post(url, json=data)
    if respuesta.status_code == 201:
        nuevo_usuario = respuesta.json()
        print("✅ Usuario creado correctamente:")
        print(f"ID: {nuevo_usuario['id']}")
        print(f"Nombre: {nuevo_usuario['name']}")
        print(f"Email: {nuevo_usuario['email']}")
        return nuevo_usuario['id']
    else:
        print("❌ Error al crear usuario:", respuesta.status_code)
        return None

def modificar_user_api(url):
    """Modifica usuario existente en API"""
    user_id = input("ID del usuario a modificar: ")
    nombre = input("Nuevo nombre: ")
    email = input("Nuevo email: ")
    username = input("Nuevo username: ")
    
    data = {
        "id": int(user_id),
        "name": nombre,
        "email": email,
        "username": username
    }
    respuesta = requests.put(f"{url}/{user_id}", json=data)
    if respuesta.status_code == 200:
        print("✅ Usuario actualizado correctamente.")
        print(f"ID del usuario modificado: {user_id}")
    else:
        print("❌ Error al actualizar usuario:", respuesta.status_code)

def eliminar_user_api(url):
    """Elimina usuario de la API"""
    user_id = input("ID del usuario a eliminar: ")
    respuesta = requests.delete(f"{url}/{user_id}")
    if respuesta.status_code == 200:
        print("✅ Usuario eliminado correctamente.")
        print(f"ID eliminado: {user_id}")
    else:
        print("❌ Error al eliminar usuario:", respuesta.status_code)

def requiere_login():
    """Verifica si el usuario está logueado"""
    global usuario_logueado
    if usuario_logueado is None:
        print("❌ Debes iniciar sesión primero.")
        return False
    print(f"👤 Sesión activa: {usuario_logueado}")
    return True

# 🚀 CARGA INICIAL DE USUARIOS PERSISTENTES
cargar_usuarios_locales()

# Menú principal
while True:
    print("\n" + "="*50)
    print("🔐 SISTEMA DE GESTIÓN DE USUARIOS")
    print("="*50)
    
    if usuario_logueado:
        print(f"👤 Usuario: {usuario_logueado} | 0. Cerrar Sesión")
    
    print("\n📋 MENÚ PRINCIPAL")
    print("1. 📝 Registro de Usuarios (Local - Persistente)")
    print("2. 🔑 Login")
    print("3. 📥 Obtener datos desde API")
    print("4. 📋 Listado usuarios locales (PERSISTENTES)")
    print("5. ➕ Crear usuario en API (devuelve ID)")
    print("6. ✏️  Modificar usuario en API")
    print("7. 🗑️  Eliminar usuario en API")
    print("8. 🚪 Salir")
    
    opcion = input("\nSeleccione una opción: ").strip()

    if opcion == "1":
        crearusuario()
    elif opcion == "2":
        login()
    elif opcion in ["3", "4", "5", "6", "7"]:
        if not requiere_login():
            continue
        url_api = "https://jsonplaceholder.typicode.com/users"
        
        if opcion == "3":
            obtener_data_users_api(url_api)
        elif opcion == "4":
            listado_users_db()
        elif opcion == "5":
            nueva_id = crear_user_api(url_api)
            if nueva_id:
                print(f"🎉 ¡Nueva ID generada: {nueva_id}!")
        elif opcion == "6":
            modificar_user_api(url_api)
        elif opcion == "7":
            eliminar_user_api(url_api)
    elif opcion == "0" and usuario_logueado:
        usuario_logueado = None
        print("🔓 Sesión cerrada.")
    elif opcion == "8":
        guardar_usuarios_locales()  # GUARDA FINAL
        print("👋 Saliendo... ¡Hasta luego!")
        break
    else:
        print("⚠️  Opción no válida.")
