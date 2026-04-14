import undetected_chromedriver as uc
from twocaptcha import TwoCaptcha
import time
import os

web = "https://www.google.com/recaptcha/api2/demo"
driver = uc.Chrome()
driver.get(web)

# Site Key
sitekey = driver.find_element(by='id', value='recaptcha-demo').get_attribute('data-sitekey')
print(sitekey)

api_key = os.environ.get("API_2CAPTCHA")
solver = TwoCaptcha(api_key)
print("Solving captcha...")
response = solver.solve_captcha(
  site_key=sitekey,
  page_url=web,
)

print(f'Captcha Key: {response["code"]}')

# Send Captcha Key to form
driver.execute_script("document.getElementById('g-recaptcha-response').value = '{}';".format(response["code"]))

# Click Submit
driver.find_element(by='xpath', value='//*[@id="recaptcha-demo-submit"]').click()

time.sleep(5)
