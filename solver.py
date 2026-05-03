#!/usr/bin/env python3
import socket
import time

def untemper(y):
    y ^= y >> 18
    y ^= (y << 15) & 0xEFC60000
    tmp = y
    for _ in range(6):
        tmp = y ^ ((tmp << 7) & 0x9D2C5680)
    y = tmp
    tmp = y
    for _ in range(3):
        tmp = y ^ (tmp >> 11)
    y = tmp
    return y & 0xFFFFFFFF


def clone_mt(outputs):
  
    import random
    assert len(outputs) >= 624
    state = [untemper(o) for o in outputs[:624]]
    rng = random.Random()
    rng.setstate((3, tuple(state + [624]), None))
    return rng

class Casino:
    def __init__(self, host, port):
        self.s = socket.socket()
        self.s.connect((host, port))
        self.s.settimeout(5)
        self.buf = b""

    def recv_until(self, marker=b"> "):
        while marker not in self.buf:
            try:
                chunk = self.s.recv(4096)
                if not chunk:
                    break
                self.buf += chunk
            except socket.timeout:
                break
        idx = self.buf.find(marker)
        if idx == -1:
            out = self.buf.decode(errors='replace')
            self.buf = b""
        else:
            out = self.buf[:idx + len(marker)].decode(errors='replace')
            self.buf = self.buf[idx + len(marker):]
        return out

    def send(self, msg):
        self.s.sendall((str(msg) + "\n").encode())

    def close(self):
        self.s.close()


def parse_ticket(text):
    for line in text.splitlines():
        if "ticket id:" in line:
            return int(line.split(":")[1].strip(), 16)
    return None


def parse_balance(text):
    for line in text.splitlines():
        if "Balance:" in line:
            try:
                return int(line.split(":")[1].strip().split()[0])
            except:
                pass
    return None

def collect_tickets(casino, count=624):
    tickets = []

    for i in range(count):
        output = casino.recv_until(b"> ")
        if i == 0:
            print("[*] Terhubung ke casino!")

        casino.send("2") 
        output = casino.recv_until(b"stake: ")
        casino.send("1") 
        output = casino.recv_until(b"> ")

        ticket = parse_ticket(output)
        if ticket is not None:
            tickets.append(ticket)

        if (i + 1) % 50 == 0:
            print(f"    [{i+1}/{count}] tickets terkumpul...")

    print(f"[+] Berhasil kumpulkan {len(tickets)} tickets!")
    return tickets

def exploit(casino, cloned_rng, target=50000):
    while True:
        output = casino.recv_until(b"> ")
        balance = parse_balance(output)
        if balance is None:
            pass
        else:
            print(f"[*] Balance saat ini: {balance}")

        if balance is not None and balance >= target:
            casino.send("3") 
            output = casino.recv_until(b"}")  
            print("\n[!!!] FLAG DITEMUKAN:")
            print(output)
            return

        predicted_ticket = cloned_rng.getrandbits(32)
        winning_number = predicted_ticket % 37

        print(f"[*] Predicted ticket: {predicted_ticket:08x} → winning: {winning_number}")
        casino.send("1")  
        output = casino.recv_until(b"stake: ")

        if balance and balance > 0:
            stake = balance
        else:
            stake = 1
        casino.send(stake)

        output = casino.recv_until(b"number")
        output2 = casino.recv_until(b"): ")
        casino.send(winning_number)

        result = casino.recv_until(b"> ")
        actual_ticket = parse_ticket(result)
        new_balance = parse_balance(result)

        if actual_ticket is not None:
            actual_winning = actual_ticket % 37
            if actual_winning == winning_number:
                print(f"[+] BENAR! ticket={actual_ticket:08x}, winning={winning_number}, balance={new_balance}")
            else:
                print(f"[-] SALAH? predicted={winning_number}, actual={actual_winning} — state mungkin off")
        if new_balance is not None:
            balance = new_balance

def main():
    HOST = "crypto.cbd2026.cloud"
    PORT = 1337

    casino = Casino(HOST, PORT)

    try:
        tickets = collect_tickets(casino, count=624)
        cloned_rng = clone_mt(tickets)
        exploit(casino, cloned_rng, target=50000)

    finally:
        casino.close()


if __name__ == "__main__":
    main()
