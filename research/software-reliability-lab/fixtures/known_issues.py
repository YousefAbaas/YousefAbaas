"""Controlled positive examples; these patterns are intentionally unsafe."""
import subprocess


def shared_items(items=[]):
    return items


def dynamic_expression(expression):
    return eval(expression)


def broad_recovery():
    try:
        perform_operation()
    except:
        return None


def shell_command(command):
    return subprocess.run(command, shell=True)
