#!/usr/bin/env python3
import getpass
import subprocess
import sys
import time
from .User import User
from .CreateUser import CreateUser
from .UpdateUser import UpdateUser

def create_user_object(user):
	user_object = CreateUser(user={"user": user, "action": "create"})
	user_object.pwd = get_password()
	user_object.home = get_home(user)
	user_object.shell = get_shell()
	user_object.create_user()

def update_user_object(user):
	user_object = UpdateUser(user={"user": user, "action": "update"})

	while True:
		subprocess.run("clear", shell=True)
		print(f"Modificando al usuario {user_object._user}...")
		print(f"    1.- Cambiar el directorio home.")
		print(f"    2.- Cambiar el grupo primario.")
		print(f"    3.- Añadir a grupo/s secundarios.")
		print(f"    4.- Eliminar de grupo/s secundarios.")
		print(f"    5.- Bloquear/desbloquear cuenta.")
		print(f"    6.- Cambiar la contraseña.")
		print(f"    7.- Cambiar el shell por defecto.")
		print(f"    8.- Salir.")

		try:
			option = int(input("Selecciona una opción -> "))

			if option not in range(1, 9):
				raise ValueError
		except KeyboardInterrupt:
			sys.exit(0)
		except ValueError:
			print("ERROR: Debes especificar un número válido.")
			time.sleep(2)
			continue
		break

	if option == 8:
		sys.exit(0)

	if option == 1:
		user_object.home = get_home(user)
	elif option == 2:
		user_object.gid = get_primary_group()
	elif option == 3:
		user_object.addgroups = get_secondary_groups(user)
	elif option == 4:
		user_object.delgroups = get_secondary_groups(user)
	elif option == 5:
		user_object.lock = True
	elif option == 6:
		user_object.pwd = get_password()
	elif option == 7:
		user_object.shell = get_shell()

	if user_object.update_user():
		update_user_object(user)

def delete_user_object(user):
	user_object = User({"user": user, "action": "delete"})
	user_object.delete_user()

def get_home(user):
	home = input(f"Introduce el directorio home (vacío para /home/{user}) -> ")
	if home == "":
		home = f"/home/{user}"

	return home

def get_primary_group():
	UpdateUser.groups_available()
	while True:
		primary_group = input("Introduce el nombre del grupo o el GID -> ")
		if primary_group == "":
			print("ERROR: Debes introducir un nombre de grupo o GID válido.")
		break

	return primary_group

def get_password():
	while True:
		pwd1 = getpass.getpass(prompt="Introduce la contraseña para el usuario -> ")
		pwd2 = getpass.getpass(prompt="Introduce la contraseña de nuevo -> ")

		if pwd1 != "" or pwd2 != "":
			if pwd1 == pwd2:
				break
			else:
				print("ERROR: Las contraseñas no coinciden. Vuelve a intentarlo...")
		else:
			print("ERROR: La constraseña no debe estar vacía.")

	return pwd1

def get_shell():
	print("# Shells disponibles: ")
	available_shells = CreateUser.available_shells()
	for shell in available_shells:
		print("    - ", shell)

	shell = input(f"Introduce la shell por defecto para el usuario (vacío para /bin/bash) -> ")
	if shell == "":
		shell = "/bin/bash"

	return shell

def get_secondary_groups(user):
	UpdateUser.user_secondary_groups(user)

	secondary_groups = []
	while True:
		group = input("Introduce el nombre de grupo o GID ('e' para salir) -> ")
		if group == "e":
			break
		if group == "":
			print("ERROR: Debes especificar un nombre de grupo o GID, o 'e' para salir.")
			continue
		secondary_groups.append(group)

	return secondary_groups
