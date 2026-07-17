#!/usr/bin/env python3
from users import user_utils
from services import service_utils

def caller(final_argument):
	action = final_argument["action"]
	name = final_argument["name"]

	if action in ("create_user", "update_user", "delete_user"):
		call_user_utils(action, name)
	elif action in ("service_install", "service_config", "service_remove"):
		service_utils.service_object(action, name)

def call_user_utils(action, user):
	if action == "create_user":
		user_utils.create_user_object(user)
	elif action == "update_user":
		user_utils.update_user_object(user)
	elif action == "delete_user":
		user_utils.delete_user_object(user)