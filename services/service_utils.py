#!/usr/bin/env python3
from .DhcpService import DhcpService
from .DnsService import DnsService
from .FtpService import FtpService
from .MailService import MailService

def service_object(action, service):
	if service == "dhcp":
		service_obj = DhcpService(name="DHCP", packets="isc-dhcp-server")
	elif service == "dns":
		service_obj = DnsService(name="DNS", packets="bind9")
	elif service == "ftp":
		service_obj = FtpService(name="FTP", packets="vsftpd")
	elif service == "mail":
		service_obj = MailService(name="Email", packets="postfix")

	if action == "service_install":
		service_obj.install()
	elif action == "service_remove":
		service_obj.uninstall()
	elif action == "service_config":
		service_obj.configure()
