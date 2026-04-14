import subprocess
from itertools import product, combinations

password = "YOUR_PASSWORD"
file = "/home/s/Downloads/9075409861130112025.pdf"

cmd = ["pdfinfo", "-upw", password, file]
print(cmd)   # debug: see exact arguments
digits = "0123456789"
length = 5
suffix = "28062006"

for p in product(digits, repeat=length):
    password = ''.join(p)+suffix
    print(password)
    cmd = ["pdfinfo", "-upw", password, file]
    print(cmd)  # debug: see exact arguments
    result=subprocess.run(cmd, check=False)
    print(result.stdout)
    if result.returncode == 0:
        print("surely correct:" + result.stdout)
        break
