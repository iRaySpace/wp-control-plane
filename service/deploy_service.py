from pathlib import Path
import docker
import requests
import subprocess
import socket
import os
import json


DOMAIN_NAME = "localtest.me"
DEPLOY_FILE = "deploy.json"

client = docker.from_env()
_data = {}


class DeployService:
    def __init__(self):
        load()

    def get_service(self, email: str):
        services = _data.get(email, [])
        return services[0] if services else None

    def get_meta(self, subdomain: str):
        container = client.containers.get(subdomain)
        return container, container.status

    async def start_service(self, email: str, subdomain: str):
        tenant_path = Path("tenants") / subdomain
        tenant_path.mkdir(parents=True, exist_ok=True)

        template_path = Path("docker-compose-template.yml")
        compose_content = template_path.read_text()
        compose_content = compose_content.replace("{{SUBDOMAIN}}", subdomain)

        port = find_port()
        compose_content = compose_content.replace("{{PORT}}", str(port))

        compose_path = tenant_path / "docker-compose.yml"
        compose_path.write_text(compose_content)

        subprocess.run(f"docker compose -f {compose_path} up -d", shell=True)

        domain = await self.add_subdomain(subdomain, port=port)

        save(email, subdomain)

        return {"message": f"Starting a service at {domain.get('message')}"}

    async def add_subdomain(self, subdomain: str, port: int):
        domain = f"http://{subdomain}.{DOMAIN_NAME}"

        caddy_path = Path("tenants") / "Caddyfile"
        entry = f"""
{domain} {{
    reverse_proxy localhost:{port}
}}
        """

        current_content = caddy_path.read_text() if caddy_path.exists() else ""
        caddy_path.write_text(current_content + entry)

        subprocess.run("docker exec caddy caddy fmt --overwrite /etc/caddy/Caddyfile", shell=True)
        subprocess.run("docker exec caddy caddy reload --config /etc/caddy/Caddyfile", shell=True)

        return {"message": domain}


def find_port():
    s = socket.socket()
    s.bind(('', 0))
    port = s.getsockname()[1]
    s.close()
    return port


def save(email: str, subdomain: str):
    _data[email] = [subdomain]
    with open(DEPLOY_FILE, "w") as f:
        f.write(json.dumps(_data))


def load():
    global _data
    try:
        with open(DEPLOY_FILE, "r") as f:
            _data = json.loads(f.read())
    except:
        _data = {}
