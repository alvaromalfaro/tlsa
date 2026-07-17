#!/usr/bin/env python3
import subprocess
import sys
import os
from .User import User

class CreateUser(User):
	def __init__(self, user, password=None, home=None, shell=None):
		super().__init__(user)
		self.pwd = password
		self.home = home
		self.shell = shell

	def create_user(self):
		cmd = f"useradd -m -d {self._home} -s {self._shell} {self._user}"
		creation = subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		if creation.returncode != 0:
			print(f"ERROR: No se ha podido crear el usuario {self._user}.")
			sys.exit(3)

		print(f"OK: Usuario {self._user} creado correctamente.")
		self.change_password()
		sys.exit(0)

	@property
	def pwd(self):
		return self._pwd

	@pwd.setter
	def pwd(self, password):
		self._pwd = password

	@property
	def home(self):
		return self._home

	@home.setter
	def home(self, home):
		if home is not None:
			if not os.path.isabs(home):
				print("ERROR: Debes especificar una ruta absoluta.")
				sys.exit(2)

		self._home = home

	@property
	def shell(self):
		return self._shell

	@shell.setter
	def shell(self, shell):
		if shell is not None:
			if shell not in (self.available_shells()):
				print("ERROR: La shell indicada no se encuentra en el sistema.")
				sys.exit(2)

		self._shell = shell

	def change_password(self):
		cmd = f"printf '{self._pwd}\n{self._pwd}\n' | passwd {self._user}"
		update = subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

		if update.returncode != 0:
			print(f"ERROR: No se ha podido establecer la contraseña del ususario. Ejecuta 'passwd {self._user}' para establecerla.")
			sys.exit(2)

		print(f"OK: Contraseña del usuario {self._user} establecida.")

	@classmethod
	def available_shells(cls):
		shell_list = []
		with open("/etc/shells", "r") as file:
			for line in file:
				if line[0] == "/":
					shell_list.append(line.rstrip())

		return shell_list
