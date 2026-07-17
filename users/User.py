#!/usr/bin/env python3
import subprocess
import sys

class User:
	def __init__(self, user):
		self.user = user

	def delete_user(self):
		confirm = input(f"¿Seguro que deseas borrar al usuario {self._user} (y/N)? ")
		if confirm.upper() == "Y":
			cmd = f"userdel -r {self._user}"
			del_user = subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
			if del_user.returncode != 0:
				print(f"ERROR: No se puede eliminar al usuario {self._user}.")
				sys.exit(2)

			cmd = f"delgroup {self._user}"
			subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

			print(f"OK: Usuario {self._user} eliminado.")
			sys.exit(0)

	@property
	def user(self):
		return self._user

	@user.setter
	def user(self, user_action):
		user = user_action["user"]
		action = user_action["action"]

		if action == "create":
			if self.search_user(user):
				print(f"ERROR: El usuario {user} ya existe.")
				sys.exit(2)

			self._user = user
		elif action in ("update", "delete"):
			if not self.search_user(user):
				print(f"ERROR: Usuario {user} no encontrado.")
				sys.exit(2)

			self._user = user

	def search_user(self, user):
		cmd = f"cat /etc/passwd | cut -d ':' -f 1 | grep -w {user}"
		search = subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		return True if search.returncode == 0 else False
