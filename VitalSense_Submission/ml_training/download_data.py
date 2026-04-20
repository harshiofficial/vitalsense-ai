import requests
import zipfile
import io
import os
import pandas as pd

# URL provided by user
DATASET_URL = "https://prod-dcd-datasets-cache-zipfiles.s3.eu-west-1.amazonaws.com/xdrwrh9zbk-2.zip?X-Amz-Security-Token=IQoJb3JpZ2luX2VjENf%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FwEaCWV1LXdlc3QtMSJIMEYCIQDEPdil1DsSKmbhloBEvF%2FDJ3Gk2zjy0JpD%2FnCISSxqAAIhAOZeD8t9sVLZOD7ws4926Msnv2iiU0sX7ZKsZG3rpfWKKpUFCKD%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FwEQBBoMMzY3MTQ3MzgzODI1Igz6nRUu1NfpNJbhC2gq6QR6DWDvnW7BVBp1VLF%2BNMkN2vYL8uIzalL6P6N2HsrSpfsDK3o5yjPirKDrqVCgs9fiidhB7EkU4gW%2FLCbTm6dAoEf4WyZh7CYTeOyggFt7zj1KQ7mBAyOMXKAmZ%2F6AH1W0kiE42T7TLfsSauWQc5kOdoK5EW9k0MWypA3TesxqIW5pDR6ot8Wi6oENy44kxakpnF0r8iqTTk15Ibz0CvpfS2TvWXtE4I01LEF3ewm78Kzn5M6mYaEF7pUyciWRWXNsCCvECZLdgqKBui2Ec1fAmbgWd7UVWnYIWcv7L6%2Bpz6Gf%2FQouyPGCAQ%2B8FVEett8%2BFdUecPeMpBcpbTYxcqQakz7CZphdaEYPSPfkj4vtcpMFxFc5leLI2ubcnO1WM7%2FqKx59TRX3NsQLn0Hj%2Fel3PRGaXRjL8CX7AEtg9JGdg5m%2Fw1a2tEWn%2Bt8vMs32Qr4QoT1TfSVJlQkd4%2BqpBMqexKSu8AGVF2lcWeTt1qBE8Fr%2B0jBC76OjQZdBzQE4fzIwkx%2Bje6ZTJI51tMRIvzCwM%2FHNsqP9SZo1fyZPnBH%2BV5xWxKpgNVcp4PbDpyCMxTC6WGeX5jw1avu5h0CnfZXo53ABNT3Mo00U5x1V%2BdGNuAvEEJhTVNv88TQJ1H2o%2FcUTxnUR0B46Ij8UK4uNA6keb9U5ca8t7YILYss4SmFA%2Bu4r3XQH%2FGOCcrkXbJeLLFHYBmE3LacVRx7NAiZapUDcpAuic5mpCq3oLVozOIXej5fK7MbvW8hp7fPlrSum7DaNax72pC%2F%2BtOz3lFWEnfUWGACTq45k3JXjNZvLQqpHPKVs3uwIWh07STCkn6vMBjqYAZfmjEdjhdaKj8%2Btx3N2Y7RJ8Eht5uEoFbN75yeGGQz%2B8xR%2BmPLV1CR7eEiyFMs7hDcMoRZ2%2Bhkgk20J4SzVRgZhY8ySiMBceGedhJqr8cth5FZjMCOok3S%2FhVvTkA5PuOQonmzZiYAH1W22pu8oZKrtsQklyh%2FGAk2myBTNwAuAoZxzfpGGTpNK7kOyoRAfWHYCzPCvDhE2&X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Date=20260210T065707Z&X-Amz-SignedHeaders=host&X-Amz-Credential=ASIAVK65QPQI5NNYLKR2%2F20260210%2Feu-west-1%2Fs3%2Faws4_request&X-Amz-Expires=300&X-Amz-Signature=c280b0a375b1a61a499715573b488d4c5f2de8778f8b38609b686e5d716dcc4b"

EXTRACT_PATH = "C:\\Users\\Harshita sree\\.gemini\\antigravity\\scratch\\smart_anemia_detection\\ml_training\\dataset"
os.makedirs(EXTRACT_PATH, exist_ok=True)

print("Downloading dataset...")
try:
    r = requests.get(DATASET_URL)
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    z.extractall(EXTRACT_PATH)
    print(f"Extracted to: {EXTRACT_PATH}")
    
    # List files
    files = []
    print("\nFiles found:")
    for root, dirs, filenames in os.walk(EXTRACT_PATH):
        for f in filenames:
            full_path = os.path.join(root, f)
            files.append(full_path)
            print(f" - {f}")
            
    # Locate the CSV
    csv_file = next((f for f in files if f.endswith('.csv')), None)
    
    if csv_file:
        print(f"\nAnalyzing: {csv_file}")
        df = pd.read_csv(csv_file)
        print("\nFirst 5 rows:")
        print(df.head())
        print("\nColumns:")
        print(df.columns.tolist())
    else:
        print("\n[!] No CSV file found in the zip.")
        
except Exception as e:
    print(f"Error: {e}")
