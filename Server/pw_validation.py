import re
import yaml
from os.path import exists

password_config: dict
pattern: str
regex: re.Pattern

def load_password_config() -> dict:
    config_path = 'Server/config.yaml'
    default_config = {
        "password_requirements": {
            "min_length": 8,
            "uppercase": True,
            "lowercase": True,
            "digits": True,
            "special": True,
            "history_count": 3,
            "blacklist": [],
            "custom_regex": None
        }
    }

    if not exists(config_path):
        with open(config_path, 'w') as f:
            yaml.dump(default_config, f)
        return default_config

    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
        if config is None:
            config = default_config
    return config

def compose_regex(config: dict) -> str:
    if config['custom_regex']:
        return config['custom_regex']


    regex_parts = []
    if config.get("uppercase"):
        regex_parts.append(r"(?=.*[A-Z])")
    if config.get("lowercase"):
        regex_parts.append(r"(?=.*[a-z])")
    if config.get("digits"):
        regex_parts.append(r"(?=.*\d)")
    if config.get("special"):
        regex_parts.append(r"(?=.*[\W_])")


    return ''.join(regex_parts) + r".{" + str(config["min_length"]) + r",}"

def setup_password_validation():
    """Initializes password validation settings."""
    global regex, password_config, pattern

    password_config = load_password_config()
    pattern = compose_regex(password_config)
    regex = re.compile(pattern)

def validate_password(password: str, pat: re.Pattern, config: dict ) -> bool:
    if not password:
        return False
    if password in config['blacklist']:
        return False
    return bool(regex.match(password))
