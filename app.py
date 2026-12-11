import socket
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime
from blockchain import Blockchain

app = Flask(__name__)
app.secret_key = "kunci_rahasia_blockchain_unsoed"
blockchain = Blockchain()

@app.template_filter('datetimeformat')
def datetimeformat(value):
    return datetime.fromtimestamp(value).strftime('%Y-%m-%d %H:%M:%S')

@app.route('/')
def index():
    is_valid, status_msg = blockchain.is_chain_valid()
    return render_template(
        'index.html',
        chain=blockchain.chain,
        nodes=list(blockchain.nodes),
        hostname=socket.gethostname(),
        is_valid=is_valid,
        status_msg=status_msg
    )

@app.route('/mine_block', methods=['POST'])
def mine_block():
    nomor = request.form.get('nomor_dokumen')
    nama = request.form.get('nama_pemilik')
    keterangan = request.form.get('keterangan')
    if nomor and nama and keterangan:
        prev = blockchain.get_previous_block()
        proof = blockchain.proof_of_work(prev['proof'])
        blockchain.create_block(proof, prev['hash'], {
            "nomor_dokumen": nomor,
            "nama_pemilik": nama,
            "keterangan": keterangan,
            "status": "TERVERIFIKASI"
        })
        flash("Block baru berhasil ditambang dan disimpan ke ledger lokal!", "success")
    return redirect(url_for('index'))

@app.route('/tamper_block', methods=['POST'])
def tamper_block():
    idx = int(request.form.get('block_index'))
    new_nama = request.form.get('new_nama')
    if 1 <= idx <= len(blockchain.chain):
        blockchain.chain[idx - 1]['data']['nama_pemilik'] = new_nama
        flash(f"Simulasi serangan: Data pada Block #{idx} diubah secara ilegal tanpa mining ulang!", "danger")
    return redirect(url_for('index'))

@app.route('/connect_node', methods=['POST'])
def connect_node():
    node_addr = request.form.get('node_address')
    if node_addr:
        blockchain.register_node(node_addr)
        flash(f"Peer Node {node_addr} berhasil didaftarkan!", "info")
    return redirect(url_for('index'))

@app.route('/sync_chain', methods=['GET'])
def sync_chain():
    if blockchain.replace_chain():
        flash("KONSENSUS BERHASIL: Ledger lokal telah disinkronkan / dipulihkan dari Peer Node yang valid!", "success")
    else:
        flash("Tidak ada perubahan: Ledger lokal sudah sinkron atau peer tidak memiliki rantai valid yang lebih baru.", "warning")
    return redirect(url_for('index'))

@app.route('/get_chain', methods=['GET'])
def get_chain():
    return jsonify({'chain': blockchain.chain, 'length': len(blockchain.chain)}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)