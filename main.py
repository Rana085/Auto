import os, sys, time, random, string, re, requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
from threading import Thread

# আকাতসুকি থিম কালার সেটিংস
R = '\033[1;31m' # Red
G = '\033[1;32m' # Green
Y = '\033[1;33m' # Yellow
C = '\033[1;36m' # Cyan
W = '\033[1;37m' # White
S = '\033[0m'    # Reset

# গ্লোবাল ভেরিয়েবল
proxies = []
success_count = 0
total_tried = 0

# ১. প্রক্সি স্ক্র্যাপার (সম্পূর্ণ ফ্রি এবং লাইফটাইম)
def scrape_proxies():
    global proxies
    try:
        res = requests.get('https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=5000&country=all&ssl=all&anonymity=elite')
        proxies = res.text.strip().split('\r\n')
    except:
        proxies = []

# ২. ডাইনামিক ইউজার এজেন্ট (ফেসবুক ডিটেকশন এড়াতে)
def get_ua():
    versions = ["10", "11", "12", "13", "14"]
    models = ["SM-S918B", "Pixel 8 Pro", "OnePlus 12", "iPhone 15 Pro"]
    return f"Mozilla/5.0 (Linux; Android {random.choice(versions)}; {random.choice(models)}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36"

# ৩. ওটিপি অটো-ফেচ লজিক
def get_otp(email):
    user, domain = email.split('@')
    url = f"https://www.1secmail.com/api/v1/?action=getMessages&login={user}&domain={domain}"
    for _ in range(15): # ৭৫ সেকেন্ড অপেক্ষা করবে
        try:
            msgs = requests.get(url).json()
            if msgs:
                msg_id = msgs[0]['id']
                content = requests.get(f"{url}&id={msg_id}").json()
                otp = re.search(r'\b\d{5}\b', content['body'])
                if otp: return otp.group()
        except: pass
        time.sleep(5)
    return None

# ৪. ব্যানার ডিজাইন
def banner():
    os.system('clear')
    print(f"""{R}
    ███████╗██████╗      █████╗ ██╗   ██╗████████╗ ██████╗ 
    ██╔════╝██╔══██╗    ██╔══██╗██║   ██║╚══██╔══╝██╔═══██╗
    █████╗  ██████╔╝    ███████║██║   ██║   ██║   ██║   ██║
    ██╔══╝  ██╔══██╗    ██╔══██║██║   ██║   ██║   ██║   ██║
    ██║     ██████╔╝    ██║  ██║╚██████╔╝   ██║   ╚██████╔╝
    ╚═╝     ╚═════╝     ╚═╝  ╚═╝ ╚═════╝    ╚═╝    ╚═════╝ 
    {W}         [ VERSION: 16.0 - ZERO BUDGET EDITION ]
    {G}         [ NO API KEY | AUTO PROXY | OTP ]
    """)
    print(f'{R}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{S}')

# ৫. মেইন রেজিস্ট্রেশন ইঞ্জিন (mbasic interface)
def create_account(t_id):
    global success_count, total_tried
    total_tried += 1
    
    session = requests.Session()
    session.headers.update({'User-Agent': get_ua()})
    
    # ফ্রি প্রক্সি সেটআপ
    if proxies:
        p = random.choice(proxies)
        session.proxies = {'http': f'http://{p}', 'https': f'http://{p}'}

    # ফ্রি টেম্প মেইল জেনারেট
    try:
        email = requests.get("https://www.1secmail.com/api/v1/?action=genRandomMailbox").json()[0]
    except: return
    
    password = "".join(random.choice(string.ascii_letters + string.digits) for _ in range(12))

    print(f'{C}[Thread-{t_id}] {W}Trying: {G}{email}{S}')

    try:
        # mbasic ব্যবহার করা হয়েছে সিকিউরিটি বাইপাস করতে
        resp = session.get("https://mbasic.facebook.com/reg/").text
        soup = BeautifulSoup(resp, 'html.parser')
        
        # হিডেন টোকেন কালেকশন
        form_data = {i.get('name'): i.get('value') for i in soup.find_all('input', type='hidden') if i.get('name')}
        form_data.update({
            'firstname': 'Itachi', 'lastname': 'Uchiha',
            'reg_email__': email, 'reg_passwd__': password,
            'birthday_day': str(random.randint(1,28)),
            'birthday_month': str(random.randint(1,12)),
            'birthday_year': str(random.randint(1995, 2005)), 'sex': '2'
        })

        # রেজিস্ট্রেশন সাবমিট
        submit = session.post("https://mbasic.facebook.com/reg/submit/", data=form_data)

        if "checkpoint" in submit.url:
            print(f'{R}[T-{t_id}] Checkpoint! (Try Airplane Mode On/Off){S}')
        elif "captcha" in submit.text.lower():
            print(f'{Y}[T-{t_id}] Captcha Detected! Skipping...{S}')
        else:
            print(f'{Y}[T-{t_id}] Waiting for OTP...{S}')
            otp = get_otp(email)
            if otp:
                print(f'{G}[T-{t_id}] SUCCESS! OTP: {otp}{S}')
                with open('Success_IDs.txt', 'a') as f:
                    f.write(f'{email} | {password} | {otp}\n')
                success_count += 1
            else:
                print(f'{R}[T-{t_id}] OTP Not Received.{S}')

    except Exception as e: pass

# ৬. রানার ফাংশন
def main():
    banner()
    scrape_proxies()
    print(f'{G}[+] লাইফটাইম ফ্রি মোড চালু হয়েছে।{S}')
    print(f'{Y}[!] বন্ধ করতে Ctrl+C চাপুন।{S}\n')

    # ৩টি থ্রেড (ফ্রি ইউজারদের জন্য এটিই সবচেয়ে নিরাপদ স্পিড)
    with ThreadPoolExecutor(max_workers=3) as executor:
        for i in range(1, 5000):
            executor.submit(create_account, i)
            time.sleep(15) # ফেসবুক ডিটেকশন এড়াতে বিরতি
            
            # প্রতি ৩০ বার পর পর প্রক্সি আপডেট
            if i % 30 == 0: scrape_proxies()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(f'\n{R}[!] টুলটি বন্ধ করা হয়েছে।{S}')
