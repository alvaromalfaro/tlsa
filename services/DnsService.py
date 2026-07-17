#!/usr/bin/env python3
import subprocess
import time
import sys
import os
from .Service import Service

class DnsService(Service):
	def configure(self):
		self.search_service(service="bind9.service")

		while True:
			subprocess.run("clear", shell=True)
			self.display_menu()
			option = self.get_option(start=1, end=9)

			if option == 8:
				sys.exit(0)

			if option in (3, 4, 5, 6, 7):
				while True:
					file = input("Indica el nombre del archivo de zona (i.e. 'db.dominio') -> ")
					if not os.path.isfile(f"/etc/bind/{file}"):
						print("ERROR: El fichero de zona indicado no existe.")
						continue
					break
				zone_file = f"/etc/bind/{file}"

			if option == 1:
				self.set_forwarder()
			elif option == 2:
				self.create_zone()
			elif option == 3:
				self.create_ns(zone_file=zone_file)
			elif option == 4:
				self.create_host(zone_file=zone_file)
			elif option == 5:
				self.create_alias(zone_file=zone_file)
			elif option == 6:
				self.create_pointer(zone_file=zone_file)
			elif option == 7:
				self.check_zone(zone_file=zone_file)

	def display_menu(self):
		print("Configurando DNS. Opciones:")
		print("    1.- Reenviador: configurar un servidor DNS como reenviador.")
		print("    2.- Crear zona: crear una nueva zona.")
		print("    3.- Registro NS: crear un nuevo registro de tipo NS.")
		print("    4.- Registro host: crear un nuevo registro de tipo host (A).")
		print("    5.- Registro alias: crear un nuevo registro de tipo alias (CNAME).")
		print("    6.- Registro puntero: crear un nuevo registro de tipo puntero (PTR).")
		print("    7.- Comprobar ficheros de configuración y zona.")
		print("    8.- Salir.")

	# configuración de reenviadores
	def set_forwarder(self):
		subprocess.run("clear", shell=True)
		print("# Configurando servidor reenviador.")

		forwarders = []
		while True:
			ip = input("Indica la dirección IP de un reenviador (o vacío para salir) -> ")

			if ip == "":
				break

			if not ip.replace(".", "").isnumeric() or not self.check_ip(ip):
				print("ERROR: Debes indicar una dirección IP válida.")
				continue

			forwarders.append(ip)

		if len(forwarders) != 0:
			search = subprocess.getoutput("grep 'forwarders {' /etc/bind/named.conf.options").replace("\t", "")
			if search[0] == "f":
				self.change_config_file(file="/etc/bind/named.conf.options", pattern="\tforwarders " + r"{.*};", repl=f"\tforwarders {{ {'; '.join(forwarders)}; }};")
			elif search[0] == "/":
				self.change_config_file(file="/etc/bind/named.conf.options", pattern="\t// forwarders {", repl=f"\tforwarders {{ {'; '.join(forwarders)}; }};")

			print("OK: Reenviadores configurados.")
			time.sleep(2)

	# creación de zona
	def create_zone(self):
		subprocess.run("clear", shell=True)
		print("# Creando nueva zona. Será necesario configurar:")
		print("     -TTL: duración (en segundos) que tendrá la información enviada como respuesta a una consulta DNS.")
		print("     -SOA: registro que indica distinta información acerca de la zona.")
		print("          ·Serial: numero incrementado con cada cambio realizado en la zona. Formato: YYYYMMDDXX.")
		print("          ·Refresh: periodo de actualización de los datos de zona (en segundos).")
		print("          ·Retry: tiempo (en segundos) en que se reintentará una actualización de datos de zona si se ha producido un fallo en la última actualización.")
		print("          ·Expire: tiempo (en segundos) tras el cual el servidor secundario considerará al primario como no disponible si no ha conseguido contactar con él.")
		print("          ·Negative cache TTL: duración (en segundos) que tendrá una respuesta DNS negativa (NXDOMAIN).")
		print("     -NS: registro que indica cuál es el servidor de nombres de la zona.")

		while True:
			try:
				print("1.- Zona directa.")
				print("2.- Zona inversa.")
				zone_option = int(input("Indica el tipo de zona -> "))
				if zone_option not in (1, 2):
					raise ValueError
				break
			except ValueError:
				print("ERROR: Debes indicar un número válido.")
				continue

		ttl, fqdn, domain, email, serial, refresh, retry, expire, negative_ttl = self.soa_values()

		if zone_option == 1:
			zone_file = f"/etc/bind/db.{domain}"
		elif zone_option == 2:
			zone_file = f"/etc/bind/db.rev.{domain}"

		# creación de fichero de zona
		print(f"# Creando fichero de zona {zone_file}...")
		create = subprocess.run(f"rm -f {zone_file} && touch {zone_file}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		if create.returncode != 0:
			print(f"ERROR: No se ha podido crear el fichero de zona {zone_file}.")
			sys.exit(4)

		self.append_config_file(file=f"{zone_file}", text=f"$TTL\t{ttl}\n@\tIN\tSOA\t{fqdn}.\t{email} (\n\t\t{serial}\n\t\t{refresh}\n\t\t{retry}\n\t\t{expire}\n\t\t{negative_ttl} )\n;\n")
		if zone_option == 1:
			search = subprocess.run(f"grep -w 'zone \"{domain}\" {{' /etc/bind/named.conf.local", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
			if search.returncode != 0:
				self.append_config_file(file="/etc/bind/named.conf.local", text=f'zone "{domain}" {{\n\ttype master;\n\tfile "{zone_file}";\n}};\n')
		elif zone_option == 2:
			while True:
				try:
					network = input("Indica la parte de la red privada sobre la que se aplicará la resolución inversa (i.e. 192.168.1) -> ")
					if not network.replace(".", "").isnumeric():
						raise SyntaxError
					break
				except SyntaxError:
					print("ERROR: El formato no es correcto.")
					continue

			network_list = network.split(".")
			network_list.reverse()
			reverse = ".".join(network_list) + ".in-addr.arpa"

			search = subprocess.run(f"grep -w 'zone \"{reverse}\" {{' /etc/bind/named.conf.local", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
			if search.returncode != 0:
				self.append_config_file(file="/etc/bind/named.conf.local", text=f'zone "{reverse}" {{\n\ttype master;\n\tfile "{zone_file}";\n}};\n')

		print("OK: Zona creada. Comenzando la creación de nuevo registro NS...")
		time.sleep(2)
		self.create_ns(zone_file=f"{zone_file}", fqdn=fqdn)

	# obtención de valores del registro SOA
	def soa_values(self):
		# obtención de valor de TTL
		while True:
			try:
				ttl = input("Introduce el TTL (vacío para 86400) -> ")
				if ttl == "":
					ttl = 86400
					break

				if int(ttl) < 1:
					raise ValueError
			except ValueError:
				print("ERROR: El valor de TTL debe ser un número entero positivo.")
				continue
			break

		# obtención de FQDN del servidor de nombres
		while True:
			fqdn = input("Indica el FQDN del servidor de la nueva zona -> ")

			if fqdn == "":
				print("ERROR: El FQDN no puede estar vacío.")
				continue

			if fqdn[-1] == ".":
				fqdn = fqdn[:-1]

			if not self.check_domain(fqdn):
				print("ERROR: Debes especificar un nombre de dominio válido.")
				continue

			hostname, domain = self.divide_fqdn(fqdn)

			print(f"Servidor: {hostname}\nDominio: {domain}")
			confirm = input("¿Continuar (y/N)? ")
			if confirm.upper() != "Y":
				continue

			break

		# obtención de email del administrador
		while True:
			email = input("Indica la cuenta de correo del administrador -> ")
			if not self.check_email(email):
				print("ERROR: Debes especificar una dirección de correo válida.")
				continue
			email = email + "."
			break

		# cálculo del valor Serial
		serial = subprocess.getoutput(f"date +%F").replace("-", "") + "00"
		print(f"Utilizando {serial} como valor de Serial.")

		# obtención de valor de Refresh
		while True:
			try:
				refresh = int(input("Indica el valor de Refresh -> "))
				if refresh < 1:
					raise ValueError
			except ValueError:
				print("ERROR: El valor de Refresh debe ser un número entero positivo.")
				continue
			break

		# obtención de valor de Retry
		while True:
			try:
				retry = int(input("Indica el valor de Retry -> "))
				if retry < 1:
					raise ValueError
			except ValueError:
				print("ERROR: El valor de Retry debe ser un número entero positivo.")
				continue
			break

		# obtención de valor de Expire
		while True:
			try:
				expire = int(input("Indica el valor de Expire -> "))
				if expire < 1:
					raise ValueError
			except ValueError:
				print("ERROR: El valor de Expire debe ser un número entero positivo.")
				continue
			break

		# obtención de valor de Negative Cache TTL
		while True:
			try:
				negative_ttl = int(input("Indica el valor de Negative Cache TTL -> "))
				if negative_ttl < 1:
					raise ValueError
			except ValueError:
				print("ERROR: El valor de Negative Cache TTL debe ser un número entero positivo.")
				continue
			break

		return ttl, fqdn, domain, email, serial, refresh, retry, expire, negative_ttl

	# creación de registro ns
	def create_ns(self, zone_file, fqdn=None):
		subprocess.run("clear", shell=True)
		print("# Creando nuevo registro NS.")

		if fqdn is None:
			fqdn = subprocess.getoutput(f"grep -w 'SOA' {zone_file} | tr -s '\t' ' ' | cut -d ' ' -f 4")
			confirm = input(f"¿Configurar {fqdn} como servidor de nombres del dominio (y/N)? ")
			if confirm.upper() != "Y":
				fqdn = input("Indica el FQDN del equipo servidor -> ")

		hostname, domain = self.divide_fqdn(fqdn)
		print(f"Servidor: {hostname}\nDominio: {domain}")
		confirm = input("¿Continuar (y/N)? ")
		search = subprocess.run(f"grep -w $'{hostname}\tIN\tNS\t{domain}' {zone_file}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		if confirm.upper() == "Y":
			if search.returncode != 0:
				self.append_config_file(file=zone_file, text=f"@\tIN\tNS\t{fqdn}.\n")
				print("OK: Registro NS creado correctamente.")
				time.sleep(2)
			elif search.returncode == 0:
				print("ERROR: Ya existe un registro de tipo NS igual en la zona.")
				time.sleep(2)

	# creación de registro host
	def create_host(self, zone_file):
		subprocess.run("clear", shell=True)
		print("# Creando nuevo registro host.")

		while True:
			host = input("Indica el nombre que se asociará al equipo -> ")
			if host == "":
				print("ERROR: El nombre del host no puede estar vacío.")
				continue
			break

		while True:
			ip = input("Indica la dirección IP a la que se asociará el nombre anterior -> ")
			if not ip.replace(".", "").isnumeric() or not self.check_ip(ip):
				print("ERROR: Debes indicar una dirección IP válida.")
				continue
			break

		search = subprocess.run(f"grep -w $'{host}\tIN\tA\t{ip}' {zone_file}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		if search.returncode != 0:
			print(f"El equipo {host} se asociará a la dirección IP {ip}.")
			confirm = input("¿Continuar (y/N)? ")
			if confirm.upper() == "Y":
				self.append_config_file(file=zone_file, text=f"{host}\tIN\tA\t{ip}\n")
				print("OK: Registro host (A) añadido a la zona.")
		elif search.returncode == 0:
			print("ERROR: Ya existe un registro de tipo host igual en la zona.")

		time.sleep(2)

	# creación de registro alias
	def create_alias(self, zone_file):
		subprocess.run("clear", shell=True)
		print("# Creando nuevo registro alias.")

		while True:
			host = input("Indica el host (FQDN) al que asignar un alias -> ")
			if host[-1] != ".":
				host = host + "."
			cname = input(f"Indica el alias que deseas asignar a {host} -> ")

			search = subprocess.run(f"grep -w $'{cname}\tIN\tCNAME\t{host}' /etc/bind/{zone_file}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
			if search.returncode != 0:
				self.append_config_file(file=zone_file, text=f"{cname}\tIN\tCNAME\t{host}\n")
				print("OK: Registro alias (CNAME) añadido a la zona.")
				time.sleep(2)
				break
			elif search.returncode == 0:
				print("ERROR: Ya existe un registro de tipo alias igual en la zona.")

	# creación de registro puntero
	def create_pointer(self, zone_file):
		subprocess.run("clear", shell=True)
		print("# Creando nuevo registro puntero.")

		print("Zonas disponibles:")
		zones = subprocess.getoutput("grep in-addr.arpa /etc/bind/named.conf.local | cut -d ' ' -f 2 | cut -d '\"' -f 2")
		zones = zones.split("\n")
		for i in zones:
			print(i)

		while True:
			zone = input("Indica un nombre de zona -> ")
			if zone not in zones:
				print("ERROR: La zona indicada no está disponible.")
				continue
			break

		while True:
			try:
				host = int(input("Indica la parte faltante de la IP del host (i.e. zona: 1.168.192, host: 20) -> "))
				if host < 1:
					raise ValueError
			except ValueError:
				print("ERROR: Debes indicar un número entero positivo.")
				continue

			zone_list = zone.split(".")
			zone_list.reverse()
			network = []
			for i in zone_list:
				try:
					int(i)
					network.append(i)
				except ValueError:
					continue

			ip = ".".join(network) + "." + str(host)

			if not self.check_ip(ip):
				print(f"ERROR: La dirección IP {ip} es errónea y no puede haber un equipo con ella.")
				continue
			break

		while True:
			hostname = input(f"Indica el FQDN del equipo al que asignar la IP {ip} -> ")
			if hostname[-1] == ".":
				hostname = hostname[:-1]

			if not self.check_domain(hostname):
				print("ERROR: El FQDN indicado no es válido.")
				continue
			break

		search = subprocess.run(f"grep -w $'{host}\tIN\tPTR\t{hostname}' {zone_file}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		if search.returncode != 0:
			print(f"El equipo {hostname} se asociará a la dirección IP {ip}.")
			confirm = input("¿Continuar (y/N)? ")
			if confirm.upper() == "Y":
				self.append_config_file(file=zone_file, text=f"{host}\tIN\tPTR\t{hostname}.\n")
				print("OK: Registro puntero (PTR) añadido a la zona.")
		elif search.returncode == 0:
			print("ERROR: Ya existe un registro de tipo puntero igual en la zona.")

		time.sleep(2)

	# comprobar ficheros de configuración y zona
	def check_zone(self, zone_file):
		subprocess.run("clear", shell=True)
		print("# Comprobando ficheros de configuración y zona.")

		print("####################################")
		print("Comprobando ficheros de configuración de Bind9 en busca de errores. Si no se muestra nada a continuación, la configuración es correcta.")
		subprocess.run("named-checkconf", shell=True)
		print("\n####################################")
		print(f"Comprobando fichero de zona {zone_file}. Si se muestra OK, la zona es correcta.")
		domain = input("Indica el dominio de la zona -> ")
		subprocess.run(f"named-checkzone {domain} {zone_file}", shell=True)
		print("####################################")
		time.sleep(5)
