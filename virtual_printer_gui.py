import requests
import time

class VirtualPrinterGUI:
    def __init__(self, server_url="http://localhost:5001"):
        self.server_url = server_url
        print("Virtual Printer Console Viewer")
        print("============================")
        self.update_loop()

    def update_loop(self):
        last_count = 0
        while True:
            try:
                response = requests.get(f"{self.server_url}/virtual_prints_text")
                if response.status_code == 200:
                    text = response.text
                    if text != "No virtual prints" and len(getattr(self, 'last_text', '')) != len(text):
                        print("\n--- Virtual Print ---\n" + text.replace('<pre>', '').replace('</pre>', ''))
                        self.last_text = text
            except:
                pass
            time.sleep(2)

if __name__ == "__main__":
    gui = VirtualPrinterGUI()