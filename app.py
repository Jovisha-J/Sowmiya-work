import streamlit as st
from web3 import Web3
from datetime import datetime

# --- Connect to Ganache ---
GANACHE_URL = "http://127.0.0.1:7545"
w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

if w3.is_connected():
    st.success("Connected to Ganache")
else:
    st.error("Failed to connect to Ganache")

# --- Ganache account (correct pair!) ---
ACCOUNT_ADDRESS = w3.to_checksum_address("0x5e5E557e8D911F24E610fabc0bE3Ac8386C4B77F")
PRIVATE_KEY = "0x815360cb185adbcf1a2a78f1258327712d9e7b4ef86ee26281bd0b0c94def93b"

# --- Check account balance ---
balance = w3.eth.get_balance(ACCOUNT_ADDRESS)
st.info(f"Account balance: {w3.from_wei(balance, 'ether')} ETH")

if balance == 0:
    st.error("Account has 0 ETH. Fund this account in Ganache to send transactions.")
    
# --- Function to store Authenticated event ---
def store_authenticated_record(details):
    try:
        data_text = (
            f"Authenticated Event:\n"
            f"Patient ID: {details['patient_id']}\n"
            f"Heart Rate: {details['heart_rate']} bpm\n"
            f"Temperature: {details['temperature']} °C\n"
            f"Blood Pressure: {details['blood_pressure']}\n"
            f"Device ID: {details['device_id']}\n"
            f"IP Address: {details['ip_address']}\n"
            f"Access Type: {details['access_type']}\n"
            f"Timestamp: {details['timestamp']}"
        )
        
        tx = {
            'from': ACCOUNT_ADDRESS,
            'to': ACCOUNT_ADDRESS,  # self-transaction
            'value': 0,
            'gas': 6721975,  # within Ganache block limit
            'gasPrice': w3.to_wei('20', 'gwei'),
            'nonce': w3.eth.get_transaction_count(ACCOUNT_ADDRESS),
            'data': w3.to_hex(text=data_text)
        }

        # Sign and send transaction
        signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        return tx_hash.hex()
    except Exception as e:
        return f"Error: {e}"

# --- Streamlit UI ---
st.title("Patient Authentication Prediction + Ganache Logging")

patient_id = st.text_input("Patient ID")
heart_rate = st.number_input("Heart Rate (bpm)", min_value=0, step=1)
temperature = st.number_input("Temperature (°C)", min_value=0.0, step=0.1)
blood_pressure = st.text_input("Blood Pressure (mmHg, e.g., 120/80)")
device_id = st.text_input("Device ID")
ip_address = st.text_input("IP Address")
access_type = st.text_input("Access Type")
action = st.selectbox("Action", options=[0, 1], format_func=lambda x: "0" if x == 0 else "1")

if st.button("Predict"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    details = {
        'patient_id': patient_id,
        'heart_rate': heart_rate,
        'temperature': temperature,
        'blood_pressure': blood_pressure,
        'device_id': device_id,
        'ip_address': ip_address,
        'access_type': access_type,
        'timestamp': timestamp
    }

    if int(action) == 0:
        st.success("Authenticated")
        tx_hash = store_authenticated_record(details)
        st.info(f"Record stored on Ganache! Transaction hash: {tx_hash}")
    else:
        st.warning("Tampered")
