from prettytable import PrettyTable
import requests
import json
from modelos import User
from datos import insertar_objeto, obtener_listado_objetos
from .negocio_geolocalizacion import crear_geolocalizacion
from .negocio_direccion import crear_direccion
from .negocio_compania import crear_compania
from modelos import User
from datos import sesion


def obtener_data_usuarios(url):
    respuesta = requests.get(url)
    if respuesta.status_code == 200:
        print("Solicitud correcta, procesando data...")
        usuarios = respuesta.json()
        for user in usuarios:
            id_geo = crear_geolocalizacion(
                user['address']['geo']['lat'],
                user['address']['geo']['lng']
            )

            id_direccion = crear_direccion(
                user['address']['street'],
                user['address']['suite'],
                user['address']['city'],
                user['address']['zipcode'],
                id_geo
            )

            id_compania = crear_compania(
                user['company']['name'],
                user['company']['catchPhrase'],
                user['company']['bs']
            )

            crear_usuario(
                user['name'],
                user['username'],
                user['email'],
                user['phone'],
                user['website'],
                id_direccion,
                id_compania
            )

    elif respuesta.status_code == 204:
        print("Consulta ejecutada correctamente, pero NO se han encontrado datos.")
    else:
        print(
            f"La solicitud falló con el siguiente código de error: {respuesta.status_code}")


def listado_usuarios():
    tabla_usuarios = PrettyTable()
    tabla_usuarios.field_names = [
        'N°', 'Nombre', 'Usuario', 'Correo', 'Teléfono', 'Sitio Web']
    listado_usuarios = obtener_listado_objetos(User)

    if listado_usuarios:
        for usuario in listado_usuarios:
            tabla_usuarios.add_row(
                [usuario.id, usuario.name, usuario.username, usuario.email, usuario.phone, usuario.website])
        print(tabla_usuarios)


def crear_usuario(nombre, nombre_usuario, correo, telefono, sitio_web, id_direccion, id_compania):
    usuario = User(
        name=nombre,
        username=nombre_usuario,
        email=correo,
        phone=telefono,
        website=sitio_web,
        addressId=id_direccion,
        companyId=id_compania
    )
    try:
        id_usuario = insertar_objeto(usuario)
        return id_usuario
    except Exception as error:
        print(f'Error al guardar al usuario: {error}')

from modelos import User
from datos import sesion

def modificar_usuario(id_usuario, nombre=None, nombreusuario=None, correo=None, telefono=None, sitioweb=None):
    usuario = sesion.query(User).get(id_usuario)
    if usuario:
        if nombre:
            usuario.name = nombre
        if nombreusuario:
            usuario.username = nombreusuario
        if correo:
            usuario.email = correo
        if telefono:
            usuario.phone = telefono
        if sitioweb:
            usuario.website = sitioweb
        try:
            sesion.commit()
            print("Usuario actualizado correctamente.")
            return True
        except Exception as error:
            sesion.rollback()
            print(f"Error al actualizar el usuario: {error}")
            return False
        finally:
            sesion.close()
    else:
        print("Usuario no encontrado.")
        return False

def modificar_usuario(id_usuario, nombre=None, correo=None):
    usuario = sesion.query(User).get(id_usuario)
    if usuario:
        if nombre:
            usuario.name = nombre
        if correo:
            usuario.email = correo
        try:
            sesion.commit()
            print(f"Usuario {id_usuario} actualizado correctamente.")
            return True
        except Exception as error:
            sesion.rollback()
            print(f"Error al actualizar el usuario {id_usuario}: {error}")
            return False
        finally:
            sesion.close()
    else:
        print(f"Usuario {id_usuario} no encontrado.")
        return False
def listar_usuarios():
    listado = sesion.query(User).all()
    if listado:
        print("=== USUARIOS DE LA API ===")
        for usuario in listado:
            print(f"{usuario.id} - {usuario.name} ({usuario.email})")
    else:
        print("No hay usuarios registrados.")
