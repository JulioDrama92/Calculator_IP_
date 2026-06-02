#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════╗
║          CALCULADORA DE SUB-REDE IP               ║
║          Suporte IPv4 · IPv6 · CIDR               ║
╚═══════════════════════════════════════════════════╝
Uso:
    python ip_calculator.py                          # modo interativo
    python ip_calculator.py 192.168.10.0 /24         # argumentos diretos
    python ip_calculator.py 192.168.10.0 255.255.255.0
"""

import ipaddress
import sys


# ─────────────────────────────────────────────
#  Funções auxiliares
# ─────────────────────────────────────────────

def get_ip_class(ip_str: str) -> str:
    """Retorna a classe do IP baseado no primeiro octeto (RFC 791)."""
    first = int(ip_str.split(".")[0])
    if first == 0:            return "Reservado  (0.x.x.x)"
    if first <= 126:          return "A"
    if first == 127:          return "Loopback   (127.x.x.x)"
    if first <= 191:          return "B"
    if first <= 223:          return "C"
    if first <= 239:          return "D  (Multicast)"
    return                           "E  (Reservado/Experimental)"


def get_ip_type(ip: ipaddress.IPv4Address) -> str:
    """Retorna o tipo do endereço IP."""
    if ip.is_loopback:    return "Loopback"
    if ip.is_private:     return "Private"
    if ip.is_multicast:   return "Multicast"
    if ip.is_link_local:  return "Link-Local  (APIPA)"
    if ip.is_reserved:    return "Reserved"
    return                        "Public"


def parse_mask(mask_str: str) -> int:
    """
    Converte qualquer forma de máscara para prefixo inteiro (/N).
    Aceita: '255.255.255.0'  |  '/24'  |  '24'
    """
    s = mask_str.strip()
    if s.startswith("/"):
        return int(s[1:])
    if "." in s:
        # máscara decimal → calcula o prefixo
        return ipaddress.IPv4Network(f"0.0.0.0/{s}").prefixlen
    return int(s)


# ─────────────────────────────────────────────
#  Motor de cálculo
# ─────────────────────────────────────────────

def calculate(ip_str: str, mask_str: str) -> dict:
    """Calcula e retorna todos os dados da sub-rede."""

    prefix_len = parse_mask(mask_str)
    ip         = ipaddress.IPv4Address(ip_str)
    network    = ipaddress.IPv4Network(f"{ip_str}/{prefix_len}", strict=False)

    net_addr   = network.network_address
    broadcast  = network.broadcast_address
    total      = network.num_addresses
    usable     = max(0, total - 2)

    hosts = list(network.hosts())
    host_range = (
        f"{hosts[0]}  –  {hosts[-1]}"
        if hosts
        else "N/A  (rede /31 ou /32)"
    )

    # ── Representações binárias ─────────────────
    bin_mask = ".".join(
        f"{int(o):08b}" for o in str(network.netmask).split(".")
    )

    # Integer, Hex e binário do IP original
    ip_int   = int(ip)
    bin_id   = f"{ip_int:032b}"
    hex_raw  = f"{ip_int:08x}"           # ex.: c0a80a00
    hex_id   = f"0x{hex_raw}"
    hex_fmt  = f"{hex_raw[:4]}.{hex_raw[4:]}"   # ex.: c0a8.0a00

    # ── DNS Reverso ─────────────────────────────
    arpa = ".".join(reversed(ip_str.split("."))) + ".in-addr.arpa"

    # ── IPv6 ────────────────────────────────────
    ipv4_mapped = f"::ffff:{hex_fmt}"
    six_to_four = f"2002:{hex_fmt}::/48"

    return {
        # ── Dados principais ────────────────────
        "ip_address":          ip_str,
        "network_address":     str(net_addr),
        "usable_host_range":   host_range,
        "broadcast_address":   str(broadcast),
        "total_hosts":         total,
        "usable_hosts":        usable,
        "subnet_mask":         str(network.netmask),
        "wildcard_mask":       str(network.hostmask),
        "binary_subnet_mask":  bin_mask,
        "ip_class":            get_ip_class(ip_str),
        "cidr_notation":       f"/{prefix_len}",
        "ip_type":             get_ip_type(ip),
        # ── Representações adicionais ────────────
        "short":               f"{net_addr} /{prefix_len}",
        "binary_id":           bin_id,
        "integer_id":          ip_int,
        "hex_id":              hex_id,
        "arpa":                arpa,
        "ipv4_mapped":         ipv4_mapped,
        "six_to_four":         six_to_four,
    }


# ─────────────────────────────────────────────
#  Exibição dos resultados
# ─────────────────────────────────────────────

_W = 72   # largura do quadro

def _hline(char="─"):
    return char * _W

def _row(label: str, value) -> str:
    val = f"{value:,}" if isinstance(value, int) else str(value)
    return f"  {label:<32} {val}"


def display(info: dict):
    print()
    print("╔" + "═" * _W + "╗")
    print(f"║{'  CALCULADORA DE SUB-REDE IP  ':^{_W}}║")
    print("╚" + "═" * _W + "╝")
    print()
    print(f"  {'─── Detalhes da Sub-rede (IPv4) ───':^{_W}}")
    print()

    main_rows = [
        ("IP Address:",            info["ip_address"]),
        ("Network Address:",       info["network_address"]),
        ("Usable Host IP Range:",  info["usable_host_range"]),
        ("Broadcast Address:",     info["broadcast_address"]),
        ("Total Number of Hosts:", info["total_hosts"]),
        ("Number of Usable Hosts:",info["usable_hosts"]),
        ("Subnet Mask:",           info["subnet_mask"]),
        ("Wildcard Mask:",         info["wildcard_mask"]),
        ("Binary Subnet Mask:",    info["binary_subnet_mask"]),
        ("IP Class:",              info["ip_class"]),
        ("CIDR Notation:",         info["cidr_notation"]),
        ("IP Type:",               info["ip_type"]),
    ]

    for label, value in main_rows:
        print(_row(label, value))

    print()
    print(f"  {_hline()}")
    print()

    extra_rows = [
        ("Short:",                 info["short"]),
        ("Binary ID:",             info["binary_id"]),
        ("Integer ID:",            info["integer_id"]),
        ("Hex ID:",                info["hex_id"]),
        ("in-addr.arpa:",          info["arpa"]),
        ("IPv4 Mapped Address:",   info["ipv4_mapped"]),
        ("6to4 Prefix:",           info["six_to_four"]),
    ]

    for label, value in extra_rows:
        print(_row(label, value))

    print()
    print("═" * (_W + 2))
    print()


# ─────────────────────────────────────────────
#  Entry-point
# ─────────────────────────────────────────────

def prompt_user() -> tuple[str, str]:
    """Solicita IP e máscara interativamente."""
    print()
    print("╔" + "─" * 52 + "╗")
    print("║   CALCULADORA DE SUB-REDE IP  (modo interativo)   ║")
    print("╚" + "─" * 52 + "╝")
    print()
    ip   = input("  Endereço IP   (ex: 192.168.10.0)          : ").strip()
    mask = input("  Máscara/CIDR  (ex: 255.255.255.0  ou  /24): ").strip()
    print()
    return ip, mask


def main():
    if len(sys.argv) == 3:
        ip_str, mask_str = sys.argv[1], sys.argv[2]
    elif len(sys.argv) == 2:
        # ex.: "192.168.10.0/24"
        ip_str, mask_str = sys.argv[1].split("/")
        mask_str = "/" + mask_str
    else:
        ip_str, mask_str = prompt_user()

    try:
        info = calculate(ip_str, mask_str)
        display(info)
    except ValueError as exc:
        print(f"\n  ❌  Erro de validação: {exc}\n")
        sys.exit(1)
    except Exception as exc:
        print(f"\n  ❌  Erro inesperado: {exc}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
