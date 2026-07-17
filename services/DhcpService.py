#!/usr/bin/env python3
import subprocess
import sys
import time
from .Service import Service

class DhcpService(Service):
	def configure(self):
		self.search_service(service="isc-dhcp-server.service")

		while True:
			subprocess.run("clear", shell=True)
			self.display_menu()
			option = self.get_option(start=1, end=10)

			if option == 9:
				sys.exit(0)

			if option == 1:
				self.set_interfaces()
			elif option == 2:
				self.set_domain_name()
			elif option == 3:
				self.set_domain_servers()
			elif option == 4:
				self.set_default_lease_time()
			elif option == 5:
				self.set_max_lease_time()
			elif option == 6:
				self.set_authoritative()
			elif option == 7:
				self.create_subnet()
			elif option == 8:
				self.fixed_address()

	def display_menu(self):
			print("# Configurando DHCP. Opciones:")
			print("    1.- Interfaces: interfaces en las que el servidor atenderá peticiones.")
			print("    2.- Dominio: configurar nombre de dominio que se enviará junto a la configuración de red.")
			print("    3.- Servidores de dominio: configurar el nombre de dominio o dirección IP de los servidores DNS.")
			print("    4.- Tiempo por defecto de la asignación: tiempo (en segundos) que durará una asignación de configuración si el cliente no solicita un tiempo de asignación distinto.")
			print("    5.- Tiempo máximo de la asignación: tiempo máximo (en segundos) que se asociará a una asignación de configuración.")
			print("    6.- Autoritativo: configurar el servidor DHCP como autoritativo para la red.")
			print("    7.- Crear subred: crear una nueva subred.")
			print("    8.- Asignación fija: asignar una dirección IP fija a un equipo.")
			print("    9.- Salir.")

	def set_interfaces(self):
		subprocess.run("clear", shell=True)
		print("# Configurando interfaces en las que servir peticiones.")
		print("# Interfaces:")
		interface_list = self.display_interfaces()
		selected_interfaces = ""

		while True:
			interface_name = input("Introduce un nombre de interfaz (o vacío para salir) -> ")
			if interface_name == "":
				break
			elif interface_name not in interface_list:
				print("ERROR: Debes especificar una interfaz válida.")
			else:
				selected_interfaces += f" {interface_name}"

		if selected_interfaces != "":
			self.change_config_file(file="/etc/default/isc-dhcp-server", pattern=r'INTERFACESv4=".*"', repl=f'INTERFACESv4="{selected_interfaces[1:]}"')
			print(f"OK: Interfaces {selected_interfaces[1:]} asignadas.")
			time.sleep(2)

	def set_domain_name(self):
		subprocess.run("clear", shell=True)
		print("# Configurando el nombre de dominio que usarán los clientes cuando traten de resolver nombres de equipo.")

		while True:
			domain = input("Introduce un nombre de dominio -> ")
			if not self.check_domain(domain=domain):
				print("ERROR: Debes especificar un nombre de dominio válido.")
				continue

			self.change_config_file(file="/etc/dhcp/dhcpd.conf", pattern=r'[^ ]option domain-name ".*";', repl=f'\noption domain-name "{domain}";')
			print(f"OK: Dominio configurado como {domain}.")
			time.sleep(2)
			break

	def set_domain_servers(self):
		subprocess.run("clear", shell=True)
		dns_list = []
		print("# Configurando los servidores DNS.")

		while True:
			dns_server = input("Introduce el nombre de equipo (equipo.dominio) o dirección IP del servidor DNS (o vacío para salir) -> ")
			if dns_server == "":
				break

			if dns_server.replace(".", "").isnumeric():
				if not self.check_ip(ip=dns_server):
					print("ERROR: Debes especificar una dirección IP válida.")
					continue
			else:
				if not self.check_domain(domain=dns_server):
					print("ERROR: Debes especificar un nombre de dominio correcto.")
					continue

			dns_list.append(dns_server)

		final_dns = ','.join(dns_list)
		self.change_config_file(file="/etc/dhcp/dhcpd.conf", pattern=r"[^ ]option domain-name-servers .*;", repl=f"\noption domain-name-servers {final_dns};")
		print(f"OK: Servidores DNS configurados como {final_dns}.")
		time.sleep(2)

	def set_default_lease_time(self):
		subprocess.run("clear", shell=True)
		print("# Configurando tiempo de asignación por defecto.")

		while True:
			try:
				default_time = int(input("Introduce una cantidad (segundos): "))
				if default_time < 1:
					raise ValueError
				else:
					break
			except ValueError:
				print("ERROR: Debes especificar un número entero positivo de segundos.")

		self.change_config_file(file="/etc/dhcp/dhcpd.conf", pattern=r"[^ ]default-lease-time .*;", repl=f"\ndefault-lease-time {default_time};")
		print(f"OK: Tiempo de asignación por defecto configurado a {default_time} segundos.")
		time.sleep(2)

	def set_max_lease_time(self):
		subprocess.run("clear", shell=True)
		print("# Configurando tiempo máximo de asignación.")

		while True:
			try:
				max_time = int(input("Introduce una cantidad (segundos): "))
				if max_time < 1:
					raise ValueError
				else:
					break
			except ValueError:
				print("ERROR: Debes especificar un número entero positivo de segundos.")

		self.change_config_file(file="/etc/dhcp/dhcpd.conf", pattern=r"[^ ]max-lease-time .*;", repl=f"\nmax-lease-time {max_time};")
		print(f"OK: Tiempo de asignación máximo configurado a {max_time} segundos.")
		time.sleep(2)

	def set_authoritative(self):
		subprocess.run("clear", shell=True)
		print("# Configurando servidor como autoritativo o no autoritativo.")

		authoritative = subprocess.getoutput("grep -w 'authoritative;' /etc/dhcp/dhcpd.conf")
		if authoritative[0] == "#":
			print("El servidor está configurado como no autoritativo.")
			confirm = input("¿Configurar como autoritativo (y/N)? ")
			if confirm.upper() == "Y":
				self.change_config_file(file="/etc/dhcp/dhcpd.conf", pattern=r"#authoritative;", repl="\nauthoritative;")
				print("OK: Servidor configurado como autoritativo.")
				time.sleep(2)
		elif authoritative[0] != "#":
			print("El servidor está configurado como autoritativo.")
			confirm = input("¿Configurar como no autoritativo (y/N)? ")
			if confirm.upper() == "Y":
				self.change_config_file(file="/etc/dhcp/dhcpd.conf", pattern=r"authoritative;", repl="\n#authoritative;")
				print("OK: Servidor configurado como no autoritativo.")
				time.sleep(2)

	def create_subnet(self):
		subprocess.run("clear", shell=True)
		print("# Creando una nueva subred.")

		while True:
			network = input("Introduce la dirección IP de la subred (formato CIDR) -> ")
			if not self.check_cidr(network):
				print("ERROR: Debes especificar una dirección IP para la subred con formato CIDR válido.")
				continue

			ip, netmask = self.cidr_to_netmask(network)
			break

		while True:
			range_start = input("Introduce la dirección de inicio del rango -> ")
			if not self.check_ip(range_start):
				print("ERROR: Debes especificar una dirección IP válida.")
				continue
			if not self.ip_in_prefix(range_start, network):
				print(f"ERROR: Debes especificar una dirección IP válida dentro de la subred {network}.")
				continue

			range_end = input("Introduce la dirección de final del rango -> ")
			if not self.check_ip(range_end):
				print("ERROR: Debes especificar una dirección IP válida.")
				continue
			if not self.ip_in_prefix(range_end, network):
				print(f"ERROR: Debes especificar una dirección IP válida dentro de la subred {network}.")
				continue

			if int(range_end.replace(".", "")) <= int(range_start.replace(".", "")):
				print("ERROR: La dirección de inicio del rango debe ser inferior a la de fin del rango.")
				continue
			break

		while True:
			router = input("Introduce la dirección IP del router -> ")
			if not self.check_ip(router):
				print("ERROR: Debes especificar una dirección IP válida.")
				continue

			if not self.ip_in_prefix(router, network):
				print(f"ERROR: La dirección IP del router debe estar dentro de la subred {network}.")
				continue
			break

		subnet = f"#\n# {network} subnet declaration\nsubnet {ip} netmask {netmask} {{\n  range {range_start} {range_end};\n  option routers {router};\n}}\n"
		self.append_config_file(file="/etc/dhcp/dhcpd.conf", text=subnet)
		print("OK: Subred configurada correctamente.")
		time.sleep(2)

	def fixed_address(self):
		subprocess.run("clear", shell=True)
		print("# Configurando una dirección IP fija para un equipo.")

		while True:
			mac = input("Introduce la dirección MAC del equipo -> ")
			if not self.check_mac(mac):
				print("ERROR: Debes especificar una dirección MAC válida.")
				continue
			break

		while True:
			address = input("Introduce la dirección IP fija que se asignará al equipo -> ")
			if not self.check_ip(address):
				print("ERROR: Debes especificar una dirección IP válida.")
			break

		name = input(f"Introduce un nombre para la asignación fija (vacío para {mac}) -> ")
		if name == "":
			name = mac

		fixed_address = f"#\n# Fixed address for {name}\nhost {name} {{\n  hardware ethernet {mac};\n  fixed-address {address};\n}}\n"
		self.append_config_file(file="/etc/dhcp/dhcpd.conf", text=fixed_address)
		print("OK: Asignación fija configurada.")
		time.sleep(2)
