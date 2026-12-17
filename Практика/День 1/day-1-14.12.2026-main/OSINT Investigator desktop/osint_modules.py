import socket
import dns.resolver
from urllib.parse import quote_plus

try:
    import whois
except ImportError:
    whois = None

try:
    import shodan
except ImportError:
    shodan = None

try:
    import ipwhois
except ImportError:
    ipwhois = None


def whois_lookup(domain: str) -> dict:
    if whois is None:
        return {"Ошибка": "python-whois не установлен"}
    try:
        w = whois.whois(domain)
        return {
            "Домен": domain, "Регистратор": w.get("registrar"),
            "Создан": str(w.get("creation_date")), "Истекает": str(w.get("expiration_date")),
            "Name servers": w.get("name_servers"), "Статус": w.get("status"),
            "Emails": w.get("emails"), "Организация": w.get("org"), "Страна": w.get("country"),
        }
    except Exception as e:
        return {"Ошибка": f"WHOIS: {e}"}


def dns_lookup(domain: str) -> dict:
    result = {"Домен": domain}
    resolver = dns.resolver.Resolver(configure=True)
    resolver.lifetime = 3.0
    for rtype in ("A", "AAAA", "MX", "TXT", "NS", "CNAME"):
        try:
            answers = resolver.resolve(domain, rtype, lifetime=3)
            result[rtype] = [str(x).strip('"') for x in answers]
        except Exception:
            result[rtype] = ["Не найдено"]
    return result


def shodan_host_lookup(ip: str, api_key: str) -> dict:
    if shodan is None:
        return {"Ошибка": "shodan не установлен"}
    if not api_key.strip():
        return {"Ошибка": "Нужен Shodan API-ключ"}
    try:
        api = shodan.Shodan(api_key.strip())
        host = api.host(ip)
        return {
            "IP": host.get("ip_str"), "Организация": host.get("org"),
            "ISP": host.get("isp"), "Страна": host.get("country_name"),
            "Город": host.get("city"), "ОС": host.get("os"),
            "Порты": host.get("ports"), "Хосты": host.get("hostnames"),
        }
    except Exception as e:
        return {"Ошибка": f"Shodan: {e}"}


def ipwhois_lookup(ip: str) -> dict:
    if ipwhois is None:
        return {"Ошибка": "ipwhois не установлен"}
    try:
        obj = ipwhois.IPWhois(ip)
        res = obj.lookup_rdap(depth=1)
        return {
            "IP": ip, "Сеть": res.get("network", {}).get("cidr"),
            "Страна": res.get("network", {}).get("country"),
            "ASN": res.get("asn"), "ASN описание": res.get("asn_description"),
            "Регистратор": res.get("asn_registry"),
        }
    except Exception as e:
        return {"Ошибка": f"IPWhois: {e}"}


def ip_from_domain(domain: str) -> dict:
    try:
        return {"Домен": domain, "IP": socket.gethostbyname(domain)}
    except Exception as e:
        return {"Ошибка": f"DNS-резолв: {e}"}


def google_dorks(query: str, site: str = "") -> list:
    q = f"site:{site} {query}" if site else query
    return [
        f"https://www.google.com/search?q={quote_plus(q)}",
        f"https://html.duckduckgo.com/html/?q={quote_plus(q)}",
        f"https://www.bing.com/search?q={quote_plus(q)}",
    ]