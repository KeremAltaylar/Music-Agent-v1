from pythonosc import udp_client

class OscClient:
    def __init__(self, ip: str = "127.0.0.1", port: int = 9000):
        self.ip = ip
        self.port = port
        self.client = udp_client.SimpleUDPClient(ip, port)
        
    def send_message(self, address: str, value):
        try:
            self.client.send_message(address, value)
            print(f"[OSC] Sent {address}: {value}")
        except Exception as e:
            print(f"OSC Error: {e}")
