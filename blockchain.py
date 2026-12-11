import hashlib
import json
from time import time
import requests

class Blockchain:
    def __init__(self):
        self.chain = []
        self.nodes = set()
        # Membuat Genesis Block dengan timestamp tetap agar identik di semua node
        self.create_block(
            proof=1,
            previous_hash='0',
            data={
                "nomor_dokumen": "GENESIS-000",
                "nama_pemilik": "Sistem Akademik UNSOED",
                "keterangan": "Inisialisasi Jaringan Blockchain",
                "status": "VALID"
            },
            timestamp=1700000000.0
        )

    def create_block(self, proof, previous_hash, data, timestamp=None):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': timestamp if timestamp is not None else time(),
            'data': data,
            'proof': proof,
            'previous_hash': previous_hash
        }
        block['hash'] = self.hash_block(block)
        self.chain.append(block)
        return block

    def get_previous_block(self):
        return self.chain[-1]

    def proof_of_work(self, previous_proof):
        new_proof = 1
        while True:
            hash_operation = hashlib.sha256(
                str(new_proof**2 - previous_proof**2).encode()
            ).hexdigest()
            if hash_operation[:4] == '0000':
                return new_proof
            new_proof += 1

    def hash_block(self, block):
        block_copy = {k: v for k, v in block.items() if k != 'hash'}
        encoded_block = json.dumps(block_copy, sort_keys=True).encode()
        return hashlib.sha256(encoded_block).hexdigest()

    def validate_chain_data(self, chain_to_check):
        for i in range(len(chain_to_check)):
            current_block = chain_to_check[i]
            if current_block['hash'] != self.hash_block(current_block):
                return False, f"PERINGATAN: Data pada Block #{current_block['index']} telah dimodifikasi! Hash tidak cocok."
            if i > 0:
                previous_block = chain_to_check[i - 1]
                if current_block['previous_hash'] != previous_block['hash']:
                    return False, f"PERINGATAN: Rantai terputus antara Block #{previous_block['index']} dan Block #{current_block['index']}!"
                hash_operation = hashlib.sha256(
                    str(current_block['proof']**2 - previous_block['proof']**2).encode()
                ).hexdigest()
                if hash_operation[:4] != '0000':
                    return False, f"PERINGATAN: Proof of Work tidak sah pada Block #{current_block['index']}!"
        return True, "AMAN: Seluruh rantai blockchain valid dan integritas data terjamin."

    def is_chain_valid(self):
        return self.validate_chain_data(self.chain)

    def register_node(self, address):
        self.nodes.add(address.strip())

    def replace_chain(self):
        longest_chain = None
        local_valid, _ = self.is_chain_valid()
        max_length = len(self.chain) if local_valid else 0

        for node in self.nodes:
            try:
                response = requests.get(f'http://{node}/get_chain', timeout=3)
                if response.status_code == 200:
                    length = response.json()['length']
                    chain = response.json()['chain']
                    is_peer_valid, _ = self.validate_chain_data(chain)
                    if is_peer_valid and length >= max_length and chain != self.chain:
                        max_length = length
                        longest_chain = chain
            except requests.exceptions.RequestException:
                continue

        if longest_chain:
            self.chain = longest_chain
            return True
        return False