#!/usr/bin/env python3
import time
import sys
import subprocess
from .CreateUser import CreateUser

class UpdateUser(CreateUser):
	def __init__(self, user, password=None, home=None, shell=None, gid=None, addgroups=None, delgroups=None, lock=False):
		super().__init__(user, password, home, shell)
		self.gid = gid
		self.addgroups = addgroups
		self.delgroups = delgroups


	def update_user(self):
		if self._home is not None:
			self.update_home()
		elif self._gid is not None:
			self.update_gid()
		elif self._addgroups is not None:
			self.add_groups()
		elif self._delgroups is not None:
			self.del_groups()
		elif self._pwd is not None:
			self.change_password()
		elif self._shell is not None:
			self.update_shell()
		elif self._lock is True:
			self.lock_account()

		time.sleep(3)
		return True

	@property
	def gid(self):
		return self._gid

	@gid.setter
	def gid(self, gid):
		if gid is not None:
			if not self.search_group(gid):
				print(f"ERROR: El grupo {gid} no existe.")
				sys.exit(2)

		self._gid = gid

	@property
	def addgroups(self):
		return self._addgroups

	@addgroups.setter
	def addgroups(self, addgroups):
		if addgroups is not None:
			for group in addgroups:
				if not self.search_group(group):
					print(f"ERROR: El grupo {group} no existe.")
					sys.exit(2)

		self._addgroups = addgroups

	@property
	def delgroups(self):
		return self._delgroups

	@delgroups.setter
	def delgroups(self, delgroups):
		if delgroups is not None:
			for group in delgroups:
				if not self.search_group(group):
					print(f"ERROR: El grupo {group} no existe.")
					sys.exit(2)

		self._delgroups = delgroups

	@property
	def lock(self):
		return self._lock

	@lock.setter
	def lock(self, lock):
		self._lock = lock

	def update_home(self):
		cmd = f"usermod -m -d {self._home} {self._user}"
		update = subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		if update.returncode != 0:
			print("ERROR: No se ha podido cambiar el directorio home del usuario.")

		print(f"OK: Directorio home cambiado a {self._home}.")

	def update_gid(self):
		update = subprocess.run(f"usermod -g {self._gid} {self._user}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		if update.returncode != 0:
			print(f"ERROR: No se ha podido cambiar el grupo principal del usuario {self._user}.")

		print(f"OK: Grupo primario del usuario {self._user} cambiado a {self._gid}.")

	def add_groups(self):
		for group in self._addgroups:
			cmd = f"usermod -a -G {group} {self._user}"
			add_to_group = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=True)
			if add_to_group.returncode != 0:
				print(f"ERROR: No se ha podido añadir a {self._user} al grupo {group}.")

			print(f"OK: Usuario {self._user} añadido a {group}.")

	def del_groups(self):
		for group in self._delgroups:
			cmd = f"getent group {group} | cut -d ':' -f 1"
			group_name = subprocess.getoutput(cmd)

			cmd = f"gpasswd -d {self._user} {group_name}"
			del_from_group = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=True)
			if del_from_group.returncode != 0:
				print(f"ERROR: No se ha podido eliminar a {self._user} del grupo {group}.")

			print(f"OK: Usuario {self._user} eliminado del grupo {group}.")

	def update_shell(self):
		cmd = f"usermod -s {self._shell} {self._user}"
		update = subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

		if update.returncode != 0:
			print(f"ERROR: No se ha podido cambiar la shell por defecto de {self._user}.")
		else:
			print(f"OK: Shell de {self._user} cambiada a {self._shell}.")

	def lock_account(self):
		cmd = f"passwd --status {self._user} | cut -d ' ' -f 2"
		search_pwd = subprocess.getoutput(cmd)
		if search_pwd == "L":
			print(f"Desbloqueando la cuenta de {self._user}...")
			cmd = f"passwd -u {self._user} && chage -E -1 {self._user}"
			unlock = subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
			if unlock.returncode != 0:
				print(f"ERROR: No se ha podido desbloquear la cuenta.")
			print("OK: Cuenta desbloqueada.")
		elif search_pwd == "P":
			print(f"Bloqueando la cuenta de {self._user}...")
			cmd = f"passwd -l {self._user} && chage -E 0 {self._user}"
			lock = subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
			if lock.returncode != 0:
				print(f"ERROR: No se ha podido bloquear la cuenta.")
			print("OK: Cuenta bloqueada.")

	def search_group(self, gidname):
		cmd = f"cat /etc/group | cut -d ':' -f 1,3 | grep -w {gidname}"
		search = subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		return True if search.returncode == 0 else False

	@classmethod
	def groups_available(cls):
		print("# Grupos disponibles (grupos de sistema no mostrados):")
		with open("/etc/group", "r") as file:
			for line in file:
				line_list = line.split(":")

				if line_list[0] == "sudo" or (int(line_list[2]) >= 1000
					and int(line_list[2]) < 60000):
						print(line_list[0], "-", line_list[2])

	@classmethod
	def user_secondary_groups(cls, user):
		print(f"# El usuario {user} es miembro de los siguientes grupos:")
		cmd = f"cat /etc/group | grep -w {user} | cut -d ':' -f 1,3"
		print(subprocess.getoutput(cmd))
