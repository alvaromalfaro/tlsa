#!/usr/bin/env python3
import subprocess
import sys
import time
import re
import validators
import socket
import struct

class Service:
	def __init__(self, name, packets=None):
		self.name = name
		self.packets = packets

	def install(self):
		print(f"Instalando el servicio {self.name}...")
		install = subprocess.run(f"apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -yq {self.packets}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		if install.returncode != 0:
			print(f"ERROR: No se pudo instalar el servicio {self.name}.")
			sys.exit(3)

		print(f"OK: Servicio {self.name} instalado.")
		sys.exit(0)

	def uninstall(self):
		confirm = input(f"Desinstalando {self.name}. ¿Continuar? (y/N) ")
		if confirm == "y" or confirm == "Y":
			print(f"Desinstalando el servicio {self.name}...")

			uninstall = subprocess.run(f"apt-get remove --purge {self.packets} -y", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=True)
			if uninstall.returncode != 0:
				print(f"ERROR: No se pudo desinstalar el servicio {self.name}.")
				sys.exit(3)

			print(f"OK: Servicio {self.name} desinstalado.")
		else:
			sys.exit(0)

	def get_option(self, start, end):
		while True:
			try:
				option = int(input("Selecciona una opción -> "))
				if option not in range(start, end):
					raise ValueError
			except KeyboardInterrupt:
				sys.exit(0)
			except ValueError:
				print("ERROR: Debes especificar una opción válida...")
				time.sleep(2)
				continue
			else:
				break

		return option

	def display_interfaces(self):
		interface_list = subprocess.getoutput("ls /sys/class/net").split("\n")
		for interface in interface_list:
			ip = subprocess.getoutput(f"ip address show {interface} | grep -w inet | sed 's/^ *//g' | cut -d ' ' -f 2")
			ip6 = subprocess.getoutput(f"ip address show {interface} | grep -w inet6 | sed 's/^ *//g' | cut -d ' ' -f 2")
			print(f"{interface}:\n    -> IPv4: {ip}\n    -> IPv6: {ip6}")

		return interface_list

	def change_config_file(self, file, pattern, repl):
		with open(file, "r+") as f:
			text = f.read()
			text_modified = re.sub(pattern, repl, text)
			f.seek(0)
			f.write(text_modified)
			f.truncate()

	def append_config_file(self, file, text):
		with open(file, "a+") as f:
			f.write(text)
			f.truncate()

	def cidr_to_netmask(self, network):
		ip, bits = network.split("/")
		host_bits = 32 - int(bits)
		netmask = socket.inet_ntoa(struct.pack("!I", (1 << 32) - (1 << host_bits)))
		return ip, netmask

	def ip_to_binary(self, ip):
		octect_list_int = ip.split(".")
		octect_list_bin = [format(int(i), '08b') for i in octect_list_int]
		binary = "".join(octect_list_bin)
		return binary

	def get_addr_network(self, address, netmask):
		ip_bin = self.ip_to_binary(address)
		network = ip_bin[0:32-(32-netmask)]
		return network

	def ip_in_prefix(self, address, prefix):
		prefix_address, net_size = prefix.split("/")
		net_size = int(net_size)
		prefix_network = self.get_addr_network(prefix_address, net_size)
		ip_network = self.get_addr_network(address, net_size)
		return ip_network == prefix_network

	def check_cidr(self, network):
		ip, bits = network.split("/")
		if not self.check_ip(ip) or int(bits) > 30:
			return False
		else:
			return True

	def divide_fqdn(self, fqdn):
		return fqdn.partition(".")[0], fqdn.partition(".")[2]

	def check_domain(self, domain):
		return validators.domain(domain)

	def check_ip(self, ip):
		return validators.ipv4(ip)

	def check_mac(self, mac):
		return validators.mac_address(mac)

	def check_email(self, email):
		return validators.email(email)

	def search_service(self, service):
		search_service = subprocess.getstatusoutput(f"systemctl list-units --full -all | grep -Fq {service}")
		if search_service[0] != 0:
			print("ERROR: Servicio no encontrado en el sistema. Deberías instalarlo primero.")
			sys.exit(3)
